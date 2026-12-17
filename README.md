# Ktor with a runtime port and a verifiable restart

A small Kotlin/JVM service with synthetic tide data. It reads `PORT` at startup, listens on every IPv4 interface and uses 8080 only when the variable is absent. A malformed or out-of-range value fails before the listener starts. The application prints no secrets and needs no database.

## Build and test

Use JDK 21 or 25, Maven 3.9 and Python 3.10+ on a Mac or Linux machine. Run on an isolated development network. The two test listeners bind all IPv4 interfaces on ports 18137 and 18138 for the duration of the checks.

```sh
mvn -B -ntp package
python3 check.py
```

The script also checks three invalid values, readiness, the JSON body, a 404 and a distinct marker after a second start. The Maven build copies runtime dependencies into `target/dependency`. Locally you can run `PORT=18137 java -cp 'target/classes:target/dependency/*' HarborKt`.

## Verify a fresh start on a public demo

Review [your allowance](https://gregale.dev/pricing) and sign in with the [Gregale CLI](https://gregale.dev/docs/cli). Choose a unique demo name. The Dockerfile uses a Java 21 build stage and a non-root Java 21 runtime.

```sh
APP=ktor-harbor-$(date +%s)
gregale deploy --name "$APP" --source=worktree --no-require-authn --rollout immediate --wait
URL="https://$APP.gregale.app"
python3 check.py "$URL"
gregale app restart "$APP" --fresh --wait
python3 check.py "$URL"
```

The two commands should print different UUIDs. Each call checks `/checks/ready`, the synthetic station and the missing station. Use one serving instance. The marker is created once when the JVM runs main. It cannot prove durable identity or zero downtime. The configured health path `/healthz` can be answered at the platform edge.

Verify the name in `$APP` and delete just the demo with `gregale app delete "$APP"`. See [Ktor’s Docker documentation](https://ktor.io/docs/docker.html) for container and host ports.
