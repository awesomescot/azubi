package main

import (
	"context"
	"database/sql"
	"encoding/csv"
	"io"
	"strconv"
	"strings"
	"time"

	_ "modernc.org/sqlite"
)

// submission is one validated sign-up. Answers is a JSON object.
type submission struct {
	Form    string
	Name    string
	Email   string
	Zip     string
	Answers string
}

type store struct {
	db *sql.DB
}

func openStore(path string) (*store, error) {
	// WAL lets "azubi-api export" read while the server is running;
	// busy_timeout makes a second writer wait instead of failing.
	dsn := "file:" + path + "?_pragma=journal_mode(WAL)&_pragma=busy_timeout(5000)"
	db, err := sql.Open("sqlite", dsn)
	if err != nil {
		return nil, err
	}
	// SQLite takes one writer at a time.
	db.SetMaxOpenConns(1)

	_, err = db.Exec(`CREATE TABLE IF NOT EXISTS submissions (
		id         INTEGER PRIMARY KEY AUTOINCREMENT,
		created_at TEXT NOT NULL,
		form       TEXT NOT NULL,
		name       TEXT NOT NULL,
		email      TEXT NOT NULL,
		zip        TEXT NOT NULL,
		answers    TEXT NOT NULL
	)`)
	if err != nil {
		db.Close()
		return nil, err
	}
	return &store{db: db}, nil
}

func (s *store) Close() error { return s.db.Close() }

func (s *store) Ping(ctx context.Context) error { return s.db.PingContext(ctx) }

func (s *store) Insert(ctx context.Context, sub submission) error {
	_, err := s.db.ExecContext(ctx,
		`INSERT INTO submissions (created_at, form, name, email, zip, answers) VALUES (?, ?, ?, ?, ?, ?)`,
		time.Now().UTC().Format(time.RFC3339), sub.Form, sub.Name, sub.Email, sub.Zip, sub.Answers)
	return err
}

// ExportCSV writes every sign-up, oldest first.
func (s *store) ExportCSV(ctx context.Context, w io.Writer) error {
	rows, err := s.db.QueryContext(ctx,
		`SELECT id, created_at, form, name, email, zip, answers FROM submissions ORDER BY id`)
	if err != nil {
		return err
	}
	defer rows.Close()

	out := csv.NewWriter(w)
	if err := out.Write([]string{"id", "created_at", "form", "name", "email", "zip", "answers"}); err != nil {
		return err
	}
	for rows.Next() {
		var id int64
		var createdAt, form, name, email, zip, answers string
		if err := rows.Scan(&id, &createdAt, &form, &name, &email, &zip, &answers); err != nil {
			return err
		}
		record := []string{strconv.FormatInt(id, 10), createdAt, form, cell(name), cell(email), cell(zip), cell(answers)}
		if err := out.Write(record); err != nil {
			return err
		}
	}
	if err := rows.Err(); err != nil {
		return err
	}
	out.Flush()
	return out.Error()
}

// cell stops a spreadsheet from running visitor-typed text as a formula when
// the export is opened.
func cell(v string) string {
	if v != "" && strings.ContainsRune("=+-@\t\r", rune(v[0])) {
		return "'" + v
	}
	return v
}
