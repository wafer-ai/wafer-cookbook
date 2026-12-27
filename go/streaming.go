// Stream a reply from Wafer token by token with Go's standard library, then read the usage.
//
// The reply arrives as server-sent events: lines that start with "data: ", each one a JSON chunk,
// ending with "data: [DONE]". With "stream_options": {"include_usage": true} the last chunk has
// no choices and carries the usage for the whole request.
//
// Run:
//
//	export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
//	go run streaming.go
package main

import (
	"bufio"
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"log"
	"net/http"
	"os"
	"strings"
)

const model = "GLM-5.3-Flash"

type usage struct {
	PromptTokens     int `json:"prompt_tokens"`
	CompletionTokens int `json:"completion_tokens"`
}

type chunk struct {
	Choices []struct {
		Delta struct {
			Content string `json:"content"`
		} `json:"delta"`
	} `json:"choices"`
	Usage *usage `json:"usage"`
}

func main() {
	key := os.Getenv("WAFER_API_KEY")
	if key == "" {
		log.Fatal("set WAFER_API_KEY")
	}

	body, err := json.Marshal(map[string]any{
		"model":            model,
		"messages":         []map[string]string{{"role": "user", "content": "Count from 1 to 10, one number per line."}},
		"reasoning_effort": "none",
		"max_tokens":       512,
		"stream":           true,
		"stream_options":   map[string]bool{"include_usage": true},
	})
	if err != nil {
		log.Fatal(err)
	}

	request, err := http.NewRequest(http.MethodPost, "https://pass.wafer.ai/v1/chat/completions", bytes.NewReader(body))
	if err != nil {
		log.Fatal(err)
	}
	request.Header.Set("Authorization", "Bearer "+key)
	request.Header.Set("Content-Type", "application/json")

	// No client timeout: it would also cut off a long stream that is still sending.
	response, err := http.DefaultClient.Do(request)
	if err != nil {
		log.Fatal(err)
	}
	defer response.Body.Close()
	if response.StatusCode != http.StatusOK {
		raw, _ := io.ReadAll(response.Body)
		log.Fatalf("%d: %s", response.StatusCode, raw)
	}

	var total *usage
	lines := bufio.NewScanner(response.Body)
	// One event is one line. The default 64 KB line limit is too small for a large chunk.
	lines.Buffer(make([]byte, 0, 64*1024), 4*1024*1024)
	for lines.Scan() {
		data, found := strings.CutPrefix(lines.Text(), "data: ")
		if !found || strings.TrimSpace(data) == "[DONE]" {
			continue
		}
		var piece chunk
		if err := json.Unmarshal([]byte(data), &piece); err != nil {
			log.Fatal(err)
		}
		if piece.Usage != nil {
			total = piece.Usage
		}
		for _, choice := range piece.Choices {
			fmt.Print(choice.Delta.Content)
		}
	}
	if err := lines.Err(); err != nil {
		log.Fatal(err)
	}

	fmt.Println()
	if total != nil {
		fmt.Printf("tokens: %d in, %d out\n", total.PromptTokens, total.CompletionTokens)
	}
}
