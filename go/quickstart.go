// First request to Wafer with Go's standard library.
//
// Wafer serves open-weight models behind an OpenAI-compatible API, so this is a plain
// HTTPS POST: no module is needed.
//
// Run:
//
//	export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
//	go run quickstart.go
package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"log"
	"net/http"
	"os"
	"time"
)

const model = "GLM-5.3"

type message struct {
	Role    string `json:"role"`
	Content string `json:"content"`
}

type chatRequest struct {
	Model    string    `json:"model"`
	Messages []message `json:"messages"`
	// Some models reason before they answer, and reasoning tokens count toward max_tokens.
	// "none" asks for the answer straight away. Leave it out to use the model's default.
	ReasoningEffort string `json:"reasoning_effort,omitempty"`
	MaxTokens       int    `json:"max_tokens"`
}

type chatResponse struct {
	Choices []struct {
		Message message `json:"message"`
	} `json:"choices"`
	Usage struct {
		PromptTokens     int `json:"prompt_tokens"`
		CompletionTokens int `json:"completion_tokens"`
	} `json:"usage"`
}

func main() {
	key := os.Getenv("WAFER_API_KEY")
	if key == "" {
		log.Fatal("set WAFER_API_KEY")
	}

	body, err := json.Marshal(chatRequest{
		Model:           model,
		Messages:        []message{{Role: "user", Content: "Reply with one word: ready"}},
		ReasoningEffort: "none",
		MaxTokens:       128,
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

	client := &http.Client{Timeout: 120 * time.Second}
	response, err := client.Do(request)
	if err != nil {
		log.Fatal(err)
	}
	defer response.Body.Close()

	raw, err := io.ReadAll(response.Body)
	if err != nil {
		log.Fatal(err)
	}
	if response.StatusCode != http.StatusOK {
		log.Fatalf("%d: %s", response.StatusCode, raw)
	}

	var reply chatResponse
	if err := json.Unmarshal(raw, &reply); err != nil {
		log.Fatal(err)
	}
	if len(reply.Choices) == 0 {
		log.Fatalf("no choices in the reply: %s", raw)
	}
	fmt.Println(reply.Choices[0].Message.Content)
	fmt.Printf("tokens: %d in, %d out\n", reply.Usage.PromptTokens, reply.Usage.CompletionTokens)
}
