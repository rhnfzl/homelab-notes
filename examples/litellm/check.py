import json
from os import environ
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def request_completion(alias):
    body = {
        "model": alias,
        "messages": [{"role": "user", "content": "Say hello from the sample gateway."}],
    }
    request = Request(
        "http://127.0.0.1:4000/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {environ['LITELLM_MASTER_KEY']}",
        },
    )
    with urlopen(request, timeout=10) as response:
        return json.load(response)


response = request_completion("sample-assistant")
message = response["choices"][0]["message"]["content"]
assert message == "The sample gateway is ready.", message
print(message)

try:
    request_completion("unknown-assistant")
except HTTPError as error:
    assert error.code == 400, error.code
    assert "unknown-assistant" in json.load(error)["error"]["message"]
    print("The proxy rejected the unknown alias with HTTP 400.")
else:
    raise AssertionError("The proxy accepted an unknown alias.")
