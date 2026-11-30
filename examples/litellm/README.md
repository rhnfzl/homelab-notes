# Route a sample request through LiteLLM

Send a synthetic chat request to a LiteLLM proxy. The proxy routes the `sample-assistant` alias to a fixed reply. This shows how clients can use a model alias through the OpenAI-compatible API.

## Run

Install Docker with the Compose plugin and `openssl`. Run these commands in this directory in the same shell.

```sh
export HOMELAB_LITELLM_KEY="sk-$(openssl rand -hex 32)"
docker compose config --quiet
docker compose up --detach --wait
docker compose exec -T proxy python - < check.py
```

The image download uses the host's network. The proxy listens on `127.0.0.1` inside its container. The container joins no Docker network and Compose publishes no ports.

The check sends a fixed prompt to `/v1/chat/completions`. It expects `The sample gateway is ready.` and verifies that the proxy returns HTTP 400 for an unknown alias. The temporary key authenticates to this proxy. [The configuration](config.yaml) uses a mock reply and sends no request to a model provider.

## Stop

```sh
docker compose down
unset HOMELAB_LITELLM_KEY
```

The example uses no database or data volume. I tested startup, the fixed reply, rejection of an unknown alias, and container removal with Docker Compose.

[LiteLLM Docker quickstart](https://docs.litellm.ai/docs/proxy/docker_quick_start) · [Mock responses](https://docs.litellm.ai/docs/completion/mock_requests) · [Offline mode](https://docs.litellm.ai/docs/proxy/outbound_requests) · [Pinned release](https://github.com/BerriAI/litellm/releases/tag/v1.111.1)
