# Stream a reply from Wafer token by token with Ruby's standard library, then read the usage.
#
# The reply arrives as server-sent events: lines that start with "data: ", each one a JSON chunk,
# ending with "data: [DONE]". With "stream_options": {"include_usage": true} the last chunk has
# no choices and carries the usage for the whole request.
#
# Run:
#   export WAFER_API_KEY="<YOUR_WAFER_API_KEY>"
#   ruby streaming.rb
require "json"
require "net/http"
require "uri"

MODEL = "GLM-5.3-Flash"

uri = URI("https://pass.wafer.ai/v1/chat/completions")
request = Net::HTTP::Post.new(uri)
request["Authorization"] = "Bearer #{ENV.fetch("WAFER_API_KEY")}"
request["Content-Type"] = "application/json"
request.body = JSON.generate(
  model: MODEL,
  messages: [{ role: "user", content: "Count from 1 to 10, one number per line." }],
  reasoning_effort: "none",
  max_tokens: 512,
  stream: true,
  stream_options: { include_usage: true }
)

usage = nil
pending = +""
$stdout.sync = true

Net::HTTP.start(uri.host, uri.port, use_ssl: true, read_timeout: 120) do |http|
  http.request(request) do |response|
    abort "#{response.code}: #{response.read_body}" unless response.is_a?(Net::HTTPSuccess)

    response.read_body do |piece|
      pending << piece
      # A network read can end in the middle of a line, so only whole lines are parsed.
      while (line = pending.slice!(/\A[^\n]*\n/))
        data = line[/\Adata: (.*)/, 1]
        next if data.nil? || data.strip == "[DONE]"

        chunk = JSON.parse(data)
        usage = chunk["usage"] if chunk["usage"]
        (chunk["choices"] || []).each do |choice|
          print choice.dig("delta", "content").to_s
        end
      end
    end
  end
end

puts
puts "tokens: #{usage["prompt_tokens"]} in, #{usage["completion_tokens"]} out" if usage
