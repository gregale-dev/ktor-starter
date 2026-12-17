import io.ktor.http.*
import io.ktor.server.application.*
import io.ktor.server.engine.*
import io.ktor.server.netty.*
import io.ktor.server.response.*
import io.ktor.server.routing.*
import java.util.UUID

fun main() {
    val raw = System.getenv("PORT") ?: "8080"
    val port = raw.toIntOrNull()?.takeIf { it in 1..65535 }
        ?: error("PORT must be a number between 1 and 65535")
    val startup = UUID.randomUUID().toString()
    embeddedServer(Netty, host = "0.0.0.0", port = port) {
        routing {
            get("/healthz") { call.respondText("ok") }
            get("/checks/ready") {
                call.response.header(HttpHeaders.CacheControl, "no-store")
                call.respondText("harbor-ready")
            }
            get("/tides/{station}") {
                call.response.header(HttpHeaders.CacheControl, "no-store")
                if (call.parameters["station"] != "pier") {
                    call.respondText("Unknown station", status = HttpStatusCode.NotFound)
                    return@get
                }
                call.respondText("""{"station":"pier","levelCm":42,"startup":"$startup"}""", ContentType.Application.Json)
            }
        }
    }.start(wait = true)
}
