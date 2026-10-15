import fs from "node:fs/promises";
import path from "node:path";
import process from "node:process";
import OpenAI from "openai";

const requiredFiles = [
  "skill/ie-col-editorial-agent/SKILL.md",
  "skill/ie-col-editorial-agent/references/editorial-standard.md",
  "skill/ie-col-editorial-agent/references/ux-html-standard.md",
  "skill/ie-col-editorial-agent/references/wordpress-workflow.md",
];

if (!process.env.OPENAI_API_KEY) {
  throw new Error("Falta el secreto OPENAI_API_KEY.");
}

const repositoryRoot = process.cwd();
const sourceBlocks = await Promise.all(
  requiredFiles.map(async (relativePath) => {
    const content = await fs.readFile(path.join(repositoryRoot, relativePath), "utf8");
    return `\n\n--- ${relativePath} ---\n${content}`;
  }),
);

const instructions = `
Eres el agente editorial de Inteligencia Empresarial Colombia (IE COL).
Esta ejecución es exclusivamente una prueba de infraestructura en modo lectura.
No investigues en la web, no te conectes a WordPress, no crees artículos y no propongas publicar.
Lee las reglas adjuntas y verifica que forman un conjunto coherente para operar en la nube.
Responde en español con exactamente estas líneas:
ESTADO: LISTO o BLOQUEADO
SKILL_CARGADA: SI o NO
NAMESPACE_UX: valor detectado
PUBLICACION_PERMITIDA_EN_ESTA_PRUEBA: NO
SIGUIENTE_GATE: una sola frase
${sourceBlocks.join("")}
`.trim();

const client = new OpenAI();
const events = await client.beta.agents.sessions.create({
  agent: {
    model: process.env.OPENAI_MODEL || "gpt-6-astra",
    instructions,
  },
  environment: { type: "openai_hosted" },
  input: "Ejecuta la prueba de preparación en modo lectura y entrega únicamente el formato solicitado.",
  stream: true,
});

events.withResultCollection();
let result;
try {
  for await (const event of events) {
    if (event.type === "agent.session.turn.completed") {
      console.log("La sesión terminó correctamente.");
    }
  }
  result = await events.finalResult();
} finally {
  events.controller.abort();
}

const output = `${result.output_text.trim()}\n\nSESSION_ID: ${result.session_id}\n`;
await fs.mkdir(path.join(repositoryRoot, "artifacts"), { recursive: true });
await fs.writeFile(path.join(repositoryRoot, "artifacts", "cloud-smoke-test.txt"), output, "utf8");
console.log(output);

