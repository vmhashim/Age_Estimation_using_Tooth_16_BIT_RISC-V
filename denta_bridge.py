
import serial
import time
from PIL import Image
from http.server import HTTPServer, BaseHTTPRequestHandler
import io

PORT = "COM20"
BAUD = 115200

print("Connecting to FPGA...")

fpga = serial.Serial(PORT, BAUD, timeout=10, write_timeout=10)
time.sleep(2)

print("FPGA connected on COM43!")


def process_image(image):
    image = image.convert("RGB")
    image.thumbnail((32, 32))

    width, height = image.size
    pixels = list(image.get_flattened_data())
    output = []

    print("Processing", len(pixels), "pixels...")

    for r, g, b in pixels:
        fpga.write(bytes([r, g, b]))
        result = fpga.read(1)

        if len(result) != 1:
            raise RuntimeError("FPGA response timeout")

        output.append(result[0])

    gray = Image.new("L", (width, height))
    gray.putdata(output)

    buffer = io.BytesIO()
    gray.save(buffer, format="PNG")

    return buffer.getvalue()


class BridgeHandler(BaseHTTPRequestHandler):

    def do_POST(self):
        if self.path != "/process":
            self.send_error(404)
            return

        try:
            length = int(self.headers["Content-Length"])
            data = self.rfile.read(length)

            image = Image.open(io.BytesIO(data))
            result = process_image(image)

            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Content-Length", str(len(result)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(result)

            print("Image processed successfully!")

        except (ConnectionAbortedError, ConnectionResetError, BrokenPipeError):
            print("Browser disconnected. Ready for another request.")

        except Exception as error:
            print("Processing error:", error)
            try:
                self.send_error(500, str(error))
            except OSError:
                pass

    def log_message(self, format, *args):
        print(format % args)


print("Starting DENTA VISION image bridge...")

server = HTTPServer(("127.0.0.1", 8000), BridgeHandler)
server.timeout = 1

print("Bridge ready on port 8000")

server.serve_forever()
