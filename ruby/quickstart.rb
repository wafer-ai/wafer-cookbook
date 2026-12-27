# First request to Wafer with Ruby's standard library.
#
# Wafer serves open-weight models behind an OpenAI-compatible API, so this is a plain
# HTTPS POST: no gem is needed.
#
# Run:
#   export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
#   ruby quickstart.rb
require "json"
require "net/http"
require "uri"

MODEL = "GLM-5.3"

uri = URI("https://pass.wafer.ai/v1/chat/completions")
request = Net::HTTP::Post.new(uri)
request["Authorization"] = "Bearer #{ENV.fetch("WAFER_API_KEY")}"
request["Content-Type"] = "application/json"
request.body = JSON.generate(
  model: MODEL,
  messages: [{ role: "user", content: "Reply with one word: ready" }],
  # Some models reason before they answer, and reasoning tokens count toward max_tokens.
  # "none" asks for the answer straight away. Leave it out to use the model's default.
  reasoning_effort: "none",
  max_tokens: 128
)

response = Net::HTTP.start(uri.host, uri.port, use_ssl: true, read_timeout: 120) { |http| http.request(request) }
abort "#{response.code}: #{response.body}" unless response.is_a?(Net::HTTPSuccess)

reply = JSON.parse(response.body)
puts reply["choices"][0]["message"]["content"]
puts "tokens: #{reply["usage"]["prompt_tokens"]} in, #{reply["usage"]["completion_tokens"]} out"
