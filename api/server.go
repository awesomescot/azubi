package main

import (
	"encoding/json"
	"errors"
	"fmt"
	"log"
	"net"
	"net/http"
	"net/mail"
	"slices"
	"strings"
	"sync"
	"time"
	"unicode/utf8"
)

const (
	maxBodyBytes = 16 << 10

	// One visitor may send a few forms (a correction, both pages); a script
	// may not send hundreds.
	perVisitorLimit  = 5
	perVisitorWindow = 10 * time.Minute

	// Ceiling for everyone together, so a flood from many addresses cannot
	// fill the volume.
	globalLimit  = 300
	globalWindow = time.Hour
)

// The forms on the website. A submission names the one it came from.
var knownForms = []string{"vans", "kids"}

type config struct {
	AllowedOrigins []string
	TrustProxy     bool
}

type server struct {
	store   *store
	cfg     config
	visitor *limiter
	global  *limiter
}

func newServer(st *store, cfg config) http.Handler {
	s := &server{
		store:   st,
		cfg:     cfg,
		visitor: newLimiter(perVisitorLimit, perVisitorWindow),
		global:  newLimiter(globalLimit, globalWindow),
	}
	mux := http.NewServeMux()
	mux.HandleFunc("GET /health", s.health)
	mux.HandleFunc("POST /interest", s.interest)
	mux.HandleFunc("OPTIONS /interest", func(w http.ResponseWriter, r *http.Request) {
		w.WriteHeader(http.StatusNoContent)
	})
	return s.cors(mux)
}

// cors answers the browser's cross-origin checks. The website and this API
// are on different hosts, so the browser only lets the page read a response
// that names the page's origin. A request from any other website is refused.
// Requests with no Origin header (curl, health checks) are not browsers and
// pass through; the rate limits still apply to them.
func (s *server) cors(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.Header().Add("Vary", "Origin")
		if origin := r.Header.Get("Origin"); origin != "" {
			if !slices.Contains(s.cfg.AllowedOrigins, origin) {
				writeError(w, http.StatusForbidden, "This website is not allowed to send forms here.")
				return
			}
			w.Header().Set("Access-Control-Allow-Origin", origin)
			w.Header().Set("Access-Control-Allow-Methods", "POST, OPTIONS")
			w.Header().Set("Access-Control-Allow-Headers", "Content-Type")
			w.Header().Set("Access-Control-Max-Age", "86400")
		}
		next.ServeHTTP(w, r)
	})
}

func (s *server) health(w http.ResponseWriter, r *http.Request) {
	if err := s.store.Ping(r.Context()); err != nil {
		log.Printf("health: %v", err)
		writeError(w, http.StatusServiceUnavailable, "Database unavailable.")
		return
	}
	writeJSON(w, http.StatusOK, map[string]bool{"ok": true})
}

// request is what the website sends. Answers holds the form-specific
// questions, keyed by the label shown on the page; each value is a string or
// a list of strings (ticked checkboxes).
type request struct {
	Form    string         `json:"form"`
	Name    string         `json:"name"`
	Email   string         `json:"email"`
	Zip     string         `json:"zip"`
	Answers map[string]any `json:"answers"`
	// Website is a field people never see. Only programs that fill in every
	// field give it a value.
	Website string `json:"website"`
}

func (s *server) interest(w http.ResponseWriter, r *http.Request) {
	if !s.visitor.Allow(s.clientIP(r)) {
		writeError(w, http.StatusTooManyRequests, "Too many sign-ups from this connection. Please try again later.")
		return
	}

	var req request
	body := http.MaxBytesReader(w, r.Body, maxBodyBytes)
	if err := json.NewDecoder(body).Decode(&req); err != nil {
		var tooBig *http.MaxBytesError
		if errors.As(err, &tooBig) {
			writeError(w, http.StatusRequestEntityTooLarge, "That is too much text. Please shorten it and try again.")
			return
		}
		writeError(w, http.StatusBadRequest, "The form could not be read.")
		return
	}

	sub, err := validate(req)
	if err != nil {
		writeError(w, http.StatusBadRequest, err.Error())
		return
	}

	// Tell a form-filling program it worked, and keep nothing.
	if strings.TrimSpace(req.Website) != "" {
		writeJSON(w, http.StatusOK, map[string]bool{"ok": true})
		return
	}

	if !s.global.Allow("all") {
		log.Print("interest: global limit reached, refusing sign-ups")
		writeError(w, http.StatusServiceUnavailable, "We can't take sign-ups right now. Please try again later.")
		return
	}

	if err := s.store.Insert(r.Context(), sub); err != nil {
		log.Printf("interest: save failed: %v", err)
		writeError(w, http.StatusInternalServerError, "Your sign-up could not be saved. Please try again.")
		return
	}
	log.Printf("interest: saved a %s sign-up", sub.Form)
	writeJSON(w, http.StatusOK, map[string]bool{"ok": true})
}

func validate(req request) (submission, error) {
	if !slices.Contains(knownForms, req.Form) {
		return submission{}, errors.New("Unknown form.")
	}

	email := strings.TrimSpace(req.Email)
	addr, err := mail.ParseAddress(email)
	if err != nil || addr.Address != email || len(email) > 254 || !strings.Contains(email[strings.LastIndex(email, "@")+1:], ".") {
		return submission{}, errors.New("Please enter a valid email address.")
	}

	name, err := text("Name", req.Name, 200)
	if err != nil {
		return submission{}, err
	}
	zip, err := text("ZIP code", req.Zip, 20)
	if err != nil {
		return submission{}, err
	}

	if len(req.Answers) > 20 {
		return submission{}, errors.New("Too many answers.")
	}
	answers := make(map[string]any, len(req.Answers))
	for key, value := range req.Answers {
		k, err := text("Question", key, 100)
		if err != nil || k == "" {
			return submission{}, errors.New("Unreadable question.")
		}
		switch v := value.(type) {
		case string:
			t, err := text(k, v, 2000)
			if err != nil {
				return submission{}, err
			}
			answers[k] = t
		case []any:
			if len(v) > 20 {
				return submission{}, fmt.Errorf("%s has too many choices.", k)
			}
			choices := make([]string, 0, len(v))
			for _, item := range v {
				str, ok := item.(string)
				if !ok {
					return submission{}, fmt.Errorf("%s could not be read.", k)
				}
				t, err := text(k, str, 200)
				if err != nil {
					return submission{}, err
				}
				choices = append(choices, t)
			}
			answers[k] = choices
		default:
			return submission{}, fmt.Errorf("%s could not be read.", k)
		}
	}
	encoded, err := json.Marshal(answers)
	if err != nil {
		return submission{}, errors.New("The answers could not be read.")
	}

	return submission{Form: req.Form, Name: name, Email: email, Zip: zip, Answers: string(encoded)}, nil
}

// text trims a value and enforces a length, counted in characters.
func text(label, value string, max int) (string, error) {
	value = strings.TrimSpace(value)
	if !utf8.ValidString(value) || strings.ContainsRune(value, 0) {
		return "", fmt.Errorf("%s could not be read.", label)
	}
	if utf8.RuneCountInString(value) > max {
		return "", fmt.Errorf("%s is too long (%d characters at most).", label, max)
	}
	return value, nil
}

// clientIP is the visitor's address, used only in memory for rate limiting
// and never stored. Behind the ingress every connection comes from the
// ingress pod, which passes the real address in X-Real-IP.
func (s *server) clientIP(r *http.Request) string {
	if s.cfg.TrustProxy {
		if ip := strings.TrimSpace(r.Header.Get("X-Real-IP")); ip != "" {
			return ip
		}
	}
	host, _, err := net.SplitHostPort(r.RemoteAddr)
	if err != nil {
		return r.RemoteAddr
	}
	return host
}

func writeJSON(w http.ResponseWriter, status int, v any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(v)
}

func writeError(w http.ResponseWriter, status int, message string) {
	writeJSON(w, status, map[string]string{"error": message})
}

// limiter allows a fixed number of events per key in each time window.
type limiter struct {
	mu     sync.Mutex
	max    int
	window time.Duration
	now    func() time.Time
	seen   map[string]*bucket
}

type bucket struct {
	start time.Time
	count int
}

func newLimiter(max int, window time.Duration) *limiter {
	return &limiter{max: max, window: window, now: time.Now, seen: make(map[string]*bucket)}
}

func (l *limiter) Allow(key string) bool {
	l.mu.Lock()
	defer l.mu.Unlock()
	now := l.now()

	// Forget expired visitors before the map can grow without bound.
	if len(l.seen) >= 10000 {
		for k, b := range l.seen {
			if now.Sub(b.start) >= l.window {
				delete(l.seen, k)
			}
		}
		if len(l.seen) >= 10000 {
			return false
		}
	}

	b := l.seen[key]
	if b == nil || now.Sub(b.start) >= l.window {
		l.seen[key] = &bucket{start: now, count: 1}
		return true
	}
	if b.count >= l.max {
		return false
	}
	b.count++
	return true
}
