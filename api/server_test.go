package main

import (
	"bytes"
	"context"
	"net/http"
	"net/http/httptest"
	"path/filepath"
	"strings"
	"testing"
)

const site = "https://awesomescot.github.io"

func newTestServer(t *testing.T) (http.Handler, *store) {
	t.Helper()
	st, err := openStore(filepath.Join(t.TempDir(), "test.db"))
	if err != nil {
		t.Fatalf("openStore: %v", err)
	}
	t.Cleanup(func() { st.Close() })
	return newServer(st, config{AllowedOrigins: []string{site}}), st
}

func post(h http.Handler, origin, body string) *httptest.ResponseRecorder {
	req := httptest.NewRequest(http.MethodPost, "/interest", strings.NewReader(body))
	req.Header.Set("Content-Type", "application/json")
	if origin != "" {
		req.Header.Set("Origin", origin)
	}
	rec := httptest.NewRecorder()
	h.ServeHTTP(rec, req)
	return rec
}

func export(t *testing.T, st *store) string {
	t.Helper()
	var buf bytes.Buffer
	if err := st.ExportCSV(context.Background(), &buf); err != nil {
		t.Fatalf("ExportCSV: %v", err)
	}
	return buf.String()
}

func rowCount(t *testing.T, st *store) int {
	t.Helper()
	return strings.Count(strings.TrimSpace(export(t, st)), "\n")
}

const validVans = `{"form":"vans","name":"Ada","email":"ada@example.com","zip":"94110",
	"answers":{"Your van":"Ford Transit","Which classes would you take?":["Electrical","Heat"]}}`

func TestInterestStoresSubmission(t *testing.T) {
	h, st := newTestServer(t)
	rec := post(h, site, validVans)
	if rec.Code != http.StatusOK {
		t.Fatalf("status = %d, body %s", rec.Code, rec.Body)
	}
	if got := rec.Header().Get("Access-Control-Allow-Origin"); got != site {
		t.Errorf("Access-Control-Allow-Origin = %q, want %q", got, site)
	}
	out := export(t, st)
	for _, want := range []string{"vans", "Ada", "ada@example.com", "94110", "Ford Transit", "Electrical"} {
		if !strings.Contains(out, want) {
			t.Errorf("export is missing %q:\n%s", want, out)
		}
	}
}

func TestInterestRejectsBadInput(t *testing.T) {
	cases := map[string]string{
		"not json":         `nope`,
		"unknown form":     `{"form":"boats","email":"a@example.com"}`,
		"missing email":    `{"form":"kids"}`,
		"malformed email":  `{"form":"kids","email":"not-an-email"}`,
		"email with name":  `{"form":"kids","email":"Ada <a@example.com>"}`,
		"email no domain":  `{"form":"kids","email":"a@localhost"}`,
		"name too long":    `{"form":"kids","email":"a@example.com","name":"` + strings.Repeat("x", 201) + `"}`,
		"answer is number": `{"form":"kids","email":"a@example.com","answers":{"q":5}}`,
		"answer is nested": `{"form":"kids","email":"a@example.com","answers":{"q":[["x"]]}}`,
	}
	for name, body := range cases {
		t.Run(name, func(t *testing.T) {
			h, st := newTestServer(t)
			if rec := post(h, site, body); rec.Code != http.StatusBadRequest {
				t.Errorf("status = %d, want 400 (body %s)", rec.Code, rec.Body)
			}
			if n := rowCount(t, st); n != 0 {
				t.Errorf("stored %d rows, want 0", n)
			}
		})
	}
}

func TestInterestRejectsOversizedBody(t *testing.T) {
	h, _ := newTestServer(t)
	body := `{"form":"kids","email":"a@example.com","answers":{"q":"` + strings.Repeat("x", maxBodyBytes) + `"}}`
	if rec := post(h, site, body); rec.Code != http.StatusRequestEntityTooLarge {
		t.Errorf("status = %d, want 413", rec.Code)
	}
}

func TestHoneypotIsAcceptedButNotStored(t *testing.T) {
	h, st := newTestServer(t)
	rec := post(h, site, `{"form":"kids","email":"bot@example.com","website":"http://spam.example"}`)
	if rec.Code != http.StatusOK {
		t.Fatalf("status = %d, want 200", rec.Code)
	}
	if n := rowCount(t, st); n != 0 {
		t.Errorf("stored %d rows, want 0", n)
	}
}

func TestOtherWebsitesAreRefused(t *testing.T) {
	h, st := newTestServer(t)
	rec := post(h, "https://evil.example", validVans)
	if rec.Code != http.StatusForbidden {
		t.Errorf("status = %d, want 403", rec.Code)
	}
	if got := rec.Header().Get("Access-Control-Allow-Origin"); got != "" {
		t.Errorf("Access-Control-Allow-Origin = %q, want none", got)
	}
	if n := rowCount(t, st); n != 0 {
		t.Errorf("stored %d rows, want 0", n)
	}
}

func TestPreflight(t *testing.T) {
	h, _ := newTestServer(t)
	req := httptest.NewRequest(http.MethodOptions, "/interest", nil)
	req.Header.Set("Origin", site)
	req.Header.Set("Access-Control-Request-Method", "POST")
	req.Header.Set("Access-Control-Request-Headers", "content-type")
	rec := httptest.NewRecorder()
	h.ServeHTTP(rec, req)

	if rec.Code != http.StatusNoContent {
		t.Errorf("status = %d, want 204", rec.Code)
	}
	if got := rec.Header().Get("Access-Control-Allow-Origin"); got != site {
		t.Errorf("Access-Control-Allow-Origin = %q, want %q", got, site)
	}
	if got := rec.Header().Get("Access-Control-Allow-Headers"); got != "Content-Type" {
		t.Errorf("Access-Control-Allow-Headers = %q", got)
	}
}

func TestRateLimitPerVisitor(t *testing.T) {
	h, st := newTestServer(t)
	for i := range perVisitorLimit {
		if rec := post(h, site, validVans); rec.Code != http.StatusOK {
			t.Fatalf("request %d: status = %d", i+1, rec.Code)
		}
	}
	if rec := post(h, site, validVans); rec.Code != http.StatusTooManyRequests {
		t.Errorf("status = %d, want 429", rec.Code)
	}
	if n := rowCount(t, st); n != perVisitorLimit {
		t.Errorf("stored %d rows, want %d", n, perVisitorLimit)
	}
}

func TestExportNeutralizesFormulas(t *testing.T) {
	h, st := newTestServer(t)
	post(h, site, `{"form":"kids","email":"a@example.com","name":"=HYPERLINK(\"http://x\")"}`)
	if out := export(t, st); !strings.Contains(out, `'=HYPERLINK`) {
		t.Errorf("formula was not neutralized:\n%s", out)
	}
}

func TestHealth(t *testing.T) {
	h, _ := newTestServer(t)
	rec := httptest.NewRecorder()
	h.ServeHTTP(rec, httptest.NewRequest(http.MethodGet, "/health", nil))
	if rec.Code != http.StatusOK {
		t.Errorf("status = %d, want 200", rec.Code)
	}
}
