// azubi-api receives the interest forms from the Azubi website and stores
// them in a SQLite file.
//
//	azubi-api          run the HTTP server
//	azubi-api export   print every sign-up as CSV and exit
//
// Configuration (environment):
//
//	PORT             port to listen on (default 8080)
//	DB_PATH          SQLite file (default /data/azubi.db)
//	ALLOWED_ORIGINS  comma-separated browser origins allowed to post,
//	                 for example https://awesomescot.github.io
//	TRUST_PROXY      "true" when running behind the cluster ingress, so the
//	                 visitor's address is read from X-Real-IP
package main

import (
	"context"
	"errors"
	"fmt"
	"log"
	"net/http"
	"os"
	"os/signal"
	"strings"
	"syscall"
	"time"
)

func main() {
	dbPath := envOr("DB_PATH", "/data/azubi.db")

	if len(os.Args) > 1 {
		if os.Args[1] != "export" {
			fmt.Fprintf(os.Stderr, "unknown command %q (the only command is \"export\")\n", os.Args[1])
			os.Exit(2)
		}
		store, err := openStore(dbPath)
		if err != nil {
			log.Fatalf("open database: %v", err)
		}
		defer store.Close()
		if err := store.ExportCSV(context.Background(), os.Stdout); err != nil {
			log.Fatalf("export: %v", err)
		}
		return
	}

	store, err := openStore(dbPath)
	if err != nil {
		log.Fatalf("open database: %v", err)
	}
	defer store.Close()

	origins := splitList(os.Getenv("ALLOWED_ORIGINS"))
	if len(origins) == 0 {
		log.Print("warning: ALLOWED_ORIGINS is empty, so no website can post to this server")
	}

	srv := &http.Server{
		Addr: ":" + envOr("PORT", "8080"),
		Handler: newServer(store, config{
			AllowedOrigins: origins,
			TrustProxy:     os.Getenv("TRUST_PROXY") == "true",
		}),
		ReadHeaderTimeout: 5 * time.Second,
		ReadTimeout:       10 * time.Second,
		WriteTimeout:      10 * time.Second,
		IdleTimeout:       60 * time.Second,
		MaxHeaderBytes:    16 << 10,
	}

	stop := make(chan os.Signal, 1)
	signal.Notify(stop, syscall.SIGINT, syscall.SIGTERM)
	go func() {
		<-stop
		ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
		defer cancel()
		_ = srv.Shutdown(ctx)
	}()

	log.Printf("azubi-api listening on %s, database %s, origins %v", srv.Addr, dbPath, origins)
	if err := srv.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
		log.Fatalf("server: %v", err)
	}
}

func envOr(key, fallback string) string {
	if v := os.Getenv(key); v != "" {
		return v
	}
	return fallback
}

func splitList(s string) []string {
	var out []string
	for _, part := range strings.Split(s, ",") {
		if part = strings.TrimRight(strings.TrimSpace(part), "/"); part != "" {
			out = append(out, part)
		}
	}
	return out
}
