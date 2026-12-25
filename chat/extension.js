const v = require("vscode")
const http = require("http")
const fs = require("fs")
function post(port, path, body, headers = {}) {
  return new Promise((resolve, reject) => {
    const req = http.request(
      {
        host: "127.0.0.1",
        port,
        path,
        method: "POST",
        headers: { "Content-Type": "application/json", ...headers },
      },
      (r) => {
        let text = ""
        r.on("data", (d) => (text += d))
        r.on("end", () => {
          try {
            if (!text.trim()) return resolve(null)
            const json = JSON.parse(text)
            if (json.error) throw Error(JSON.stringify(json.error))
            resolve(json)
          } catch (e) {
            reject(e)
          }
        })
        r.setEncoding("utf8")
      },
    )
    req.on("error", reject)
    req.end(JSON.stringify(body))
  })
}
async function qwen(messages, structured = false) {
  const body = {
    model: "Qwen3-1.7B",
    messages,
    max_tokens: structured ? 80 : 500,
    temperature: 0,
    chat_template_kwargs: { enable_thinking: false },
  }
  if (structured)
    body.response_format = {
      type: "json_schema",
      json_schema: {
        name: "hse",
        strict: true,
        schema: {
          type: "object",
          properties: {
            section: { type: "integer", minimum: 0, maximum: 3 },
            number: { type: "integer", minimum: 0, maximum: 16 },
            year: { type: "integer", minimum: 0, maximum: 2100 },
          },
          required: ["section", "number", "year"],
          additionalProperties: false,
        },
      },
    }
  const json = await post(8091, "/v1/chat/completions", body)
  return json.choices[0].message.content.trim()
}
let id = 0
async function mcp(method, params) {
  const data = await post(
    8001,
    "/mcp",
    { jsonrpc: "2.0", id: ++id, method, params },
    { Accept: "application/json, text/event-stream" },
  )
  return data.result
}
async function hse(args) {
  const result = await mcp("tools/call", { name: "hse", arguments: args })
  if (result.isError) throw Error(result.content[0].text)
  return result.content[0].text
}
async function respond(question, progress) {
  progress("Загружаю меню через MCP")
  const info = await mcp("initialize", {
    protocolVersion: "2025-11-25",
    clientInfo: { name: "hse-chat", version: "1" },
    capabilities: {},
  })
  await post(
    8001,
    "/mcp",
    { jsonrpc: "2.0", method: "notifications/initialized" },
    { Accept: "application/json, text/event-stream" },
  )
  const tools = await mcp("tools/list", {})
  if (!tools.tools.some((t) => t.name === "hse")) throw Error("hse недоступен")
  const menu = await hse({})
  const exams = await hse({ section: 2 })
  const cols = await hse({ section: 3 })
  const sys =
    "Ты выбираешь аргументы инструмента hse. Ответь JSON. section = 0 главное меню, 1 рейтинг GPA, 2 экзамены, 3 коллоквиумы. number = номер пункта в соответствующем меню. Для рейтингов number всегда 0. year = первый год указанного учебного года. Для показа меню ставь number и year = 0. Если просят главное меню, все поля 0. Для экзамена или коллоквиума найди номер по предмету, потоку и номеру работы.\n" +
    menu +
    "\nsection 2:\n" +
    exams +
    "\nsection 3:\n" +
    cols
  progress("Qwen3 выбирает параметры запроса")
  const choice = await qwen(
    [
      { role: "system", content: sys },
      { role: "user", content: question },
    ],
    true,
  )
  const args = JSON.parse(choice)
  const query = question.toLowerCase()
  const colloquium = query.includes("коллок") || query.includes("колокв")
  const exam = query.includes("экзам")
  if (colloquium && !exam) args.section = 3
  if (exam && !colloquium) args.section = 2
  const selected = Object.fromEntries(Object.entries(args).filter(([k, x]) => x !== 0))
  const text = await hse(selected)
  return { server: info.serverInfo.name, args: selected, text: text }
}
exports.activate = function (context) {
  context.subscriptions.push(
    v.commands.registerCommand("hse.openChat", () => {
      const panel = v.window.createWebviewPanel(
        "hseStats",
        "Статистика ВШЭ · Чат",
        v.ViewColumn.One,
        { enableScripts: true, retainContextWhenHidden: true, localResourceRoots: [] },
      )
      panel.webview.html = fs.readFileSync(context.asAbsolutePath("chat.html"), "utf8")
      panel.webview.onDidReceiveMessage(async (message) => {
        try {
          const result = await respond(message.question, (p) =>
            panel.webview.postMessage({ progress: p }),
          )
          await panel.webview.postMessage(result)
        } catch (e) {
          await panel.webview.postMessage({ error: e.message })
        }
      })
    }),
  )
}
