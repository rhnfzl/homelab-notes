# Monitor a service with Uptime Kuma

Watch a sample web service go up, stop responding, and recover. The example shows why I check the endpoint a service serves. A running process alone can miss an application problem.

## Run the example

Install Docker with the Compose plugin and run these commands from this directory.

```sh
docker compose config --quiet
docker compose up --detach --wait
```

Open <http://localhost:3001> and create a local admin account. Use a unique password. If the port is in use, set `KUMA_PORT` in a local `.env` file and use that port.

Add an **HTTP(s)** monitor named **Sample service**. Set the URL to `http://sample.example.test:8080/`, the interval to 20 seconds, and the retries to zero. Wait for an **Up** result. Docker resolves the example name to the sample service inside the Compose network.

## Practice a failure and recovery

```sh
docker compose stop sample-service
```

Wait for Uptime Kuma to show a **Down** result. Start the target again.

```sh
docker compose start sample-service
```

Wait for it to return to **Up**. The dashboard records the state changes. There are no notification integrations in the example. To stop the stack, run `docker compose down`. The local volume keeps the account and monitors.

The dashboard binds to loopback. The sample service has no published port.

## What I checked

I started a fresh Compose project, created a disposable account, and checked the sample endpoint. The monitor reported **Up**, then **Down** after I stopped the sample, then **Up** when it restarted. I did not test notification delivery.

See [Uptime Kuma's installation guide](https://github.com/louislam/uptime-kuma/wiki/%F0%9F%94%A7-How-to-Install).
