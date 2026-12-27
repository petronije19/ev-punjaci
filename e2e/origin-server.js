import { createServer } from "node:http";

createServer((request, response) => {
  response.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
  response.end(`<!doctype html><html lang="sr-Latn"><body>
    <button>Proveri CORS</button><p role="status" aria-label="CORS provera"></p>
    <script>
      document.querySelector('button').onclick = async () => {
        const output = document.querySelector('[role="status"]');
        try {
          const api = new URLSearchParams(location.search).get('api');
          await fetch(api + '/chargers?town=Beograd');
          output.textContent = 'Dozvoljeno';
        } catch {
          output.textContent = 'Blokirano';
        }
      };
    </script></body></html>`);
}).listen(8099, "0.0.0.0");
