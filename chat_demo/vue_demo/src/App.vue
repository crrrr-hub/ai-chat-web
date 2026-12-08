<template>
  <div class="app">
    <!-- ===================== 顶部栏 ===================== -->
    <header class="top">
      <div class="top-inner">
        <div class="brand">
          <span class="logo"><svg viewBox="0 0 24 24" width="20" height="20"><path :d="whalePath" fill="#fff" /></svg></span>
          <span class="brand-name">鸿芯AI<em class="brand-tag">课程演示</em></span>
        </div>
        <div class="top-right">
          <button v-if="!server.ok && !server.checking" class="btn-retry" @click="checkServer">重新检测</button>
          <span class="status" :class="serverStatusClass">
            <i class="dot"></i>{{ serverStatusText }}
          </span>
          <button class="btn-new" @click="newChat" title="清空当前对话并开启新会话">
            <svg viewBox="0 0 24 24" width="16" height="16"><path d="M12 5v14M5 12h14" /></svg>
            新对话
          </button>
        </div>
      </div>
    </header>

    <!-- ===================== 消息滚动区 ===================== -->
    <main ref="listEl" class="thread">
      <!-- 空状态：欢迎页 -->
      <div v-if="!messages.length" class="hero">
        <div class="hero-logo">
          <svg viewBox="0 0 24 24" width="40" height="40"><path :d="whalePath" fill="#fff" /></svg>
        </div>
        <h1 class="hero-title">有什么可以帮你？</h1>
        <p class="hero-sub">
          纯文字走 <code>/chat</code> 流式接口（深度思考）<br />
          上传图片后自动走 <code>/chat_upload</code> 图片理解接口
        </p>
        <div class="hero-actions">
          <button v-for="s in suggestions" :key="s.prompt" class="starter" @click="useSuggestion(s)">
            <span class="starter-icon"><svg viewBox="0 0 24 24" width="15" height="15"><path d="M13 2 3 14h7l-1 8 10-12h-7l1-8z" /></svg></span>
            {{ s.label }}
          </button>
          <button class="starter starter-upload" @click="openFile">
            <span class="starter-icon">
              <svg viewBox="0 0 24 24" width="15" height="15"><path d="M21 15l-5-5L5 21" /><rect x="3" y="3" width="18" height="18" rx="2" /><circle cx="8.5" cy="8.5" r="1.5" /></svg>
            </span>
            上传一张图片，让 AI 识别内容
          </button>
        </div>
      </div>

      <!-- 对话消息 -->
      <div v-else class="msgs">
        <section v-for="m in messages" :key="m.id" class="msg" :class="m.role">
          <!-- 用户消息：右侧气泡 -->
          <div v-if="m.role === 'user'" class="body user-body">
            <div v-if="m.image" class="user-media">
              <img :src="m.image.url" :alt="m.image.name" />
              <div class="user-media-meta">
                <svg viewBox="0 0 24 24" width="14" height="14"><rect x="3" y="3" width="18" height="18" rx="2" /><circle cx="8.5" cy="8.5" r="1.5" /><path d="M21 15l-5-5L5 21" /></svg>
                {{ m.image.name }}
              </div>
            </div>
            <div v-if="m.text" class="bubble">{{ m.text }}</div>
          </div>

          <!-- AI 消息：左侧 -->
          <div v-else class="body ai-body">
            <div class="ai-logo">
              <svg viewBox="0 0 24 24" width="17" height="17"><path :d="whalePath" fill="#fff" /></svg>
            </div>
            <div class="ai-main">
              <!-- 出错提示 -->
              <div v-if="m.error && m.text" class="ai-error" v-html="md(m.text)"></div>

              <!-- 正常回复 -->
              <template v-else>
                <!-- 深度思考 -->
                <div v-if="m.thinking" class="think">
                  <button class="think-bar" @click="m.open = !m.open">
                    <svg class="spark" viewBox="0 0 24 24" width="14" height="14"><path d="M13 2 3 14h7l-1 8 10-12h-7l1-8z" /></svg>
                    <span class="think-label">深度思考</span>
                    <span v-if="m.state === 'loading'" class="think-live">进行中…</span>
                    <svg class="chev" :class="{ rot: m.open }" viewBox="0 0 24 24" width="14" height="14"><path d="M6 9l6 6 6-6" /></svg>
                  </button>
                  <div v-if="m.open" class="think-text">{{ m.thinking }}</div>
                </div>

                <!-- 正式回答（Markdown） -->
                <div v-if="m.text" class="md" v-html="md(m.text)"></div>

                <!-- 生成中的占位 -->
                <div v-else-if="m.state === 'loading'" class="pending">
                  <span class="typing"><i></i><i></i><i></i></span>
                  <span class="pending-text">{{ m.thinking ? '正在组织回答…' : '正在思考…' }}</span>
                </div>

                <!-- 完成后无内容 -->
                <p v-else-if="m.state === 'done'" class="ai-void">模型没有返回文字内容</p>
              </template>

              <!-- 操作按钮 -->
              <div v-if="m.state === 'done'" class="ops">
                <button class="op" title="复制回答" @click="copyText(m)">
                  <svg viewBox="0 0 24 24" width="15" height="15"><rect x="9" y="9" width="11" height="11" rx="2" /><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1" /></svg>
                </button>
                <button v-if="isLastAssistant(m)" class="op" title="重新生成" @click="regenerate">
                  <svg viewBox="0 0 24 24" width="15" height="15"><path d="M23 4v6h-6" /><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10" /></svg>
                </button>
              </div>
            </div>
          </div>
        </section>
      </div>
    </main>

    <!-- ===================== 底部输入区 ===================== -->
    <footer class="dock">
      <!-- 后端未连接提醒 -->
      <div v-if="!server.ok && !server.checking" class="warn">
        <svg viewBox="0 0 24 24" width="15" height="15"><circle cx="12" cy="12" r="10" /><path d="M12 8v4M12 16h.01" /></svg>
        <span>未连接后端：请先启动 <code>fastapi_server</code>（<code>uv run python main.py</code>）并配置 <code>.env</code> 中的 API Key</span>
        <button @click="checkServer">重试</button>
      </div>

      <div class="composer">
        <!-- 当前请求将走哪个接口 -->
        <div class="routebar">
          <span v-if="sending" class="pill on">
            <svg class="spinner" viewBox="0 0 24 24" width="13" height="13"><circle cx="12" cy="12" r="10" /><path d="M12 6v6l4 2" /></svg>
            {{ lastMode === 'image' ? '正在调用 /chat_upload（图片理解）…' : '正在调用 /chat（流式对话）…' }}
          </span>
          <span v-else-if="attach" class="pill on">
            <svg viewBox="0 0 24 24" width="13" height="13"><rect x="3" y="3" width="18" height="18" rx="2" /><circle cx="8.5" cy="8.5" r="1.5" /><path d="M21 15l-5-5L5 21" /></svg>
            已附加图片，发送将调用 /chat_upload
          </span>
          <span v-else class="pill">
            <svg viewBox="0 0 24 24" width="13" height="13"><path d="M21 11.5a8.38 8.38 0 0 1-9 8.5 8.5 8.5 0 0 1-3.8-.9L3 21l1.9-5.2a8.5 8.5 0 1 1 16.1-4.3z" /></svg>
            发送将调用 /chat（纯文字）
          </span>
        </div>

        <!-- 待发送图片预览 -->
        <div v-if="attach" class="preview">
          <div class="preview-img">
            <img :src="attach.url" alt="preview" />
          </div>
          <div class="preview-info">
            <p class="preview-name">{{ attach.name }}</p>
            <p class="preview-size">{{ fmtSize(attach.size) }}</p>
          </div>
          <button class="preview-x" title="移除图片" @click="removeAttach">
            <svg viewBox="0 0 24 24" width="15" height="15"><path d="M18 6 6 18M6 6l12 12" /></svg>
          </button>
        </div>

        <textarea
          ref="inputEl"
          v-model="input"
          rows="1"
          class="input"
          :placeholder="attach ? '描述图片内容，或直接发送…' : '给鸿芯AI发送消息…'"
          @input="resizeInput"
          @keydown="onKeydown"
        ></textarea>

        <div class="tools">
          <div class="tools-left">
            <button class="tool" :class="{ on: !!attach }" title="附加图片（发送时调用 /chat_upload）" @click="openFile">
              <svg viewBox="0 0 24 24" width="19" height="19"><path d="M21.44 11.05l-9.19 9.19a6 6 0 0 1-8.49-8.49l9.19-9.19a4 4 0 0 1 5.66 5.66l-9.2 9.19a2 2 0 0 1-2.83-2.83l8.49-8.48" /></svg>
            </button>
            <input ref="fileInput" type="file" accept="image/*" style="display:none" @change="pickImage" />
            <span class="tools-hint">Enter 发送 · Shift+Enter 换行</span>
          </div>
          <button v-if="sending" class="send send-stop" title="停止生成" @click="stopGenerate">
            <svg viewBox="0 0 24 24" width="16" height="16"><rect x="6" y="6" width="12" height="12" rx="2" fill="#fff" /></svg>
          </button>
          <button v-else class="send" :class="{ off: !canSend }" :disabled="!canSend" title="发送" @click="send">
            <svg viewBox="0 0 24 24" width="16" height="16"><path d="M3 11.5 21 3l-8.5 18-2.4-7.1L3 11.5z" /></svg>
          </button>
        </div>
      </div>

      <p class="legal">
        文字对话 → <code>/chat</code>（SSE 流式）&nbsp;·&nbsp; 上传图片 → <code>/chat_upload</code>（图片理解）&nbsp;·&nbsp; 内容由 AI 生成，仅供学习参考
        <template v-if="server.ok"> · 模型：{{ server.chatModel }} / {{ server.visionModel }}</template>
      </p>
    </footer>

    <!-- 轻提示 -->
    <transition name="fade">
      <div v-if="toast" class="toast">{{ toast }}</div>
    </transition>
  </div>
</template>

<script setup>
import { ref, computed, nextTick, onMounted } from 'vue'
import { marked } from 'marked'

// ============================================================
// 常量
// ============================================================
const BASE = 'http://127.0.0.1:8000'          // FastAPI 后端地址
const MAX_IMAGE_SIZE = 15 * 1024 * 1024        // 图片上限 15MB

// 鲸鱼 Logo 路径（来自 simple-icons 图标库）
const whalePath = 'M23.748 4.651c-.254-.124-.364.113-.512.233c-.051.04-.094.09-.137.137c-.372.397-.806.657-1.373.626c-.829-.046-1.537.214-2.163.848c-.133-.782-.575-1.248-1.247-1.548c-.352-.155-.708-.311-.955-.65c-.172-.24-.219-.509-.305-.774c-.055-.16-.11-.323-.293-.35c-.2-.031-.278.136-.356.276c-.313.572-.434 1.202-.422 1.84c.027 1.436.633 2.58 1.838 3.393c.137.094.172.187.129.323c-.082.28-.18.553-.266.833c-.055.179-.137.218-.328.14a5.5 5.5 0 0 1-1.737-1.179c-.857-.828-1.631-1.743-2.597-2.46a12 12 0 0 0-.689-.47c-.985-.957.13-1.743.387-1.836c.27-.098.094-.433-.778-.428c-.872.003-1.67.295-2.687.685a3 3 0 0 1-.465.136a9.6 9.6 0 0 0-2.883-.101c-1.885.21-3.39 1.1-4.497 2.622C.082 8.776-.231 10.854.152 13.02c.403 2.284 1.568 4.175 3.36 5.653c1.857 1.533 3.997 2.284 6.438 2.14c1.482-.085 3.132-.284 4.994-1.86c.47.234.962.328 1.78.398c.629.058 1.235-.031 1.705-.129c.735-.155.684-.836.418-.961c-2.155-1.004-1.682-.595-2.112-.926c1.095-1.295 2.768-3.598 3.284-6.733c.05-.346.115-.834.108-1.114c-.004-.171.035-.238.23-.257a4.2 4.2 0 0 0 1.545-.475c1.397-.763 1.96-2.016 2.093-3.517c.02-.23-.004-.467-.247-.588M11.58 18.168c-2.088-1.642-3.101-2.183-3.52-2.16c-.39.024-.32.472-.234.763c.09.288.207.487.371.74c.114.167.192.416-.113.603c-.673.416-1.842-.14-1.897-.168c-1.361-.801-2.5-1.86-3.301-3.306c-.775-1.393-1.225-2.888-1.299-4.482c-.02-.385.094-.522.477-.592a4.7 4.7 0 0 1 1.53-.038c2.131.311 3.946 1.264 5.467 2.774c.868.86 1.525 1.887 2.202 2.89c.72 1.066 1.494 2.082 2.48 2.915c.348.291.626.513.892.677c-.802.09-2.14.109-3.055-.615zm1.001-6.44a.306.306 0 0 1 .415-.287a.3.3 0 0 1 .113.074a.3.3 0 0 1 .086.214c0 .17-.136.307-.308.307a.303.303 0 0 1-.306-.307m3.11 1.596c-.2.081-.4.151-.591.16a1.25 1.25 0 0 1-.798-.254c-.274-.23-.47-.358-.551-.758a1.7 1.7 0 0 1 .015-.588c.07-.327-.007-.537-.238-.727c-.188-.156-.426-.199-.689-.199a.6.6 0 0 1-.254-.078a.253.253 0 0 1-.114-.358a1 1 0 0 1 .192-.21c.356-.202.767-.136 1.146.016c.352.144.618.408 1.001.782c.392.451.462.576.685.915c.176.264.336.536.446.848c.066.194-.02.353-.25.45'

// Markdown 渲染：先转义 HTML 防 XSS，再做 GFM 转换
function md(src) {
  const escaped = String(src || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;')
  return marked.parse(escaped, { gfm: true, breaks: true })
}

// ============================================================
// 状态
// ============================================================
const messages = ref([])      // 会话消息 [{ id, role, text, thinking?, image?, ... }]
const input = ref('')         // 输入框内容
const attach = ref(null)      // 待发送图片 { file, name, url, size }
const sending = ref(false)    // 是否正在请求中
const lastMode = ref('text')  // 最近一次请求类型 text | image
const toast = ref('')         // 轻提示

const inputEl = ref(null)
const listEl = ref(null)
const fileInput = ref(null)

let stopFn = null             // 停止当前请求的控制器
let stoppedByUser = false     // 是否为用户手动停止
let seq = 0
let toastTimer = null
const uid = () => `${Date.now().toString(36)}-${seq++}`

// 后端自检状态
const server = ref({ checking: true, ok: false, chatModel: '', visionModel: '' })
const serverStatusClass = computed(() => ({
  checking: server.value.checking,
  ok: server.value.ok,
  bad: !server.value.checking && !server.value.ok,
}))
const serverStatusText = computed(() => {
  if (server.value.checking) return '正在检测后端…'
  return server.value.ok ? '后端已连接' : '后端未连接'
})

const canSend = computed(() => !sending.value && (input.value.trim() !== '' || !!attach.value))

const suggestions = [
  { label: '用 Python 写一个快速排序，并解释思路', prompt: '用 Python 写一个快速排序，并解释思路' },
  { label: '用三句话介绍你自己', prompt: '用三句话介绍你自己' },
  { label: '帮我规划一份 7 天入门大模型的学习计划', prompt: '帮我规划一份 7 天入门大模型的学习计划' },
]

// ============================================================
// 工具函数
// ============================================================
function fmtSize(bytes) {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(0) + ' KB'
  return (bytes / 1024 / 1024).toFixed(1) + ' MB'
}

function flash(msg) {
  toast.value = msg
  clearTimeout(toastTimer)
  toastTimer = setTimeout(() => (toast.value = ''), 2200)
}

function resizeInput() {
  const el = inputEl.value
  if (!el) return
  el.style.height = 'auto'
  el.style.height = Math.min(el.scrollHeight, 220) + 'px'
}

function scrollBottom(force) {
  nextTick(() => {
    const el = listEl.value
    if (!el) return
    if (force || el.scrollHeight - el.scrollTop - el.clientHeight < 140) {
      el.scrollTop = el.scrollHeight
    }
  })
}

// ============================================================
// 后端自检
// ============================================================
async function checkServer() {
  server.value.checking = true
  try {
    const res = await fetch(`${BASE}/deepseek`)
    const json = await res.json()
    server.value.ok = res.ok && json && json.code === 0
    if (server.value.ok) {
      server.value.chatModel = json.data?.default_models?.chat || ''
      server.value.visionModel = json.data?.default_models?.vision || ''
    }
  } catch (e) {
    server.value.ok = false
  } finally {
    server.value.checking = false
  }
}

// ============================================================
// 图片选择 / 移除
// ============================================================
function openFile() {
  if (!sending.value && fileInput.value) fileInput.value.click()
}

function pickImage(evt) {
  const file = evt.target.files && evt.target.files[0]
  evt.target.value = '' // 允许重复选择同一文件
  if (!file) return
  if (!file.type.startsWith('image/')) {
    flash('仅支持上传图片文件')
    return
  }
  if (file.size > MAX_IMAGE_SIZE) {
    flash('图片不能超过 15MB')
    return
  }
  if (attach.value) URL.revokeObjectURL(attach.value.url)
  attach.value = { file, name: file.name, url: URL.createObjectURL(file), size: file.size }
  flash('已附加图片，发送时调用 /chat_upload')
}

function removeAttach() {
  if (attach.value) {
    URL.revokeObjectURL(attach.value.url)
    attach.value = null
  }
}

// ============================================================
// 发送消息
// ============================================================
async function send() {
  if (!canSend.value) return

  const text = input.value.trim()
  const img = attach.value
  // 路由规则：上传了图片 -> /chat_upload；没有上传 -> /chat
  const question = text || (img ? '这张图片里有什么？' : '')

  sending.value = true
  lastMode.value = img ? 'image' : 'text'
  stoppedByUser = false

  // 1. 插入用户消息（带图片的保留缩略图）
  messages.value.push(
    img
      ? { id: uid(), role: 'user', text: question, image: { name: img.name, url: img.url, size: img.size } }
      : { id: uid(), role: 'user', text, image: null }
  )

  // 2. 清空输入与待发送图片
  input.value = ''
  if (img) attach.value = null
  resizeInput()

  // 3. 插入 AI 回复占位，随流式/请求实时填充
  const ai = {
    id: uid(),
    role: 'assistant',
    text: '',
    thinking: '',
    imageMode: !!img,
    state: 'loading', // loading | done
    open: true,       // 是否展开“深度思考”
    error: false,
  }
  messages.value.push(ai)
  scrollBottom(true)

  try {
    if (img) await askImage(ai, img.file, question) // 有图 -> /chat_upload
    else await askText(ai)                           // 无图 -> /chat
  } catch (e) {
    ai.error = true
    ai.text = ai.text ? ai.text + '\n' + friendlyError(e) : friendlyError(e)
  } finally {
    ai.state = 'done'
    sending.value = false
    stopFn = null
    scrollBottom(true)
  }
}

// 无图：调用 POST /chat，SSE 流式接收 reasoning + content
async function askText(ai) {
  const ctrl = new AbortController()
  stopFn = () => {
    stoppedByUser = true
    ctrl.abort()
  }
  const timer = setTimeout(() => ctrl.abort(), 180000) // 180s 兜底

  let res
  try {
    res = await fetch(`${BASE}/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      // 服务端不保存历史，前端把文字对话历史原样传回
      body: JSON.stringify({ messages: buildTextHistory() }),
      signal: ctrl.signal,
    })
  } catch (e) {
    clearTimeout(timer)
    throw e
  }

  // HTTP 层错误（如未配置 API Key）返回的是统一 JSON
  if (!res.ok || !res.body) {
    clearTimeout(timer)
    let msg = `请求失败（HTTP ${res.status}）`
    try {
      const json = await res.json()
      if (json && json.message) msg = json.message
    } catch (_) {}
    throw new Error(msg)
  }

  const reader = res.body.getReader()
  const decoder = new TextDecoder()
  let buf = ''
  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    buf += decoder.decode(value, { stream: true })
    const lines = buf.split('\n')
    buf = lines.pop()
    for (const line of lines) {
      const payload = line.replace(/^data:\s*/, '').trim()
      if (!payload) continue
      let obj
      try { obj = JSON.parse(payload) } catch (_) { continue }
      if (obj.type === 'reasoning') {
        ai.thinking += obj.delta || '' // 深度思考（灰色过程）
        ai.open = true
      } else if (obj.type === 'content') {
        ai.text += obj.delta || ''     // 正式回答
      } else if (obj.type === 'error') {
        ai.error = true
        ai.text = (ai.text ? ai.text + '\n' : '') + '[错误] ' + (obj.message || '未知错误')
      }
    }
    scrollBottom(false)
  }
  clearTimeout(timer)
  // 生成结束后收起思考过程（可点击“深度思考”再展开）
  if (!ai.error) ai.open = false
}

// 有图：调用 POST /chat_upload（multipart：file + question），返回完整回答
async function askImage(ai, file, question) {
  const fd = new FormData()
  fd.append('file', file)
  fd.append('question', question)

  const ctrl = new AbortController()
  stopFn = () => {
    stoppedByUser = true
    ctrl.abort()
  }
  const timer = setTimeout(() => ctrl.abort(), 120000) // 120s 兜底

  let res
  try {
    res = await fetch(`${BASE}/chat_upload`, { method: 'POST', body: fd, signal: ctrl.signal })
  } catch (e) {
    clearTimeout(timer)
    throw e
  }
  clearTimeout(timer)

  let json = null
  try { json = await res.json() } catch (_) {}

  if (!res.ok || !json || json.code !== 0) {
    throw new Error((json && json.message) || `请求失败（HTTP ${res.status}）`)
  }
  const reply = json.data && json.data.reply
  ai.text = reply || '（模型没有返回内容）'
}

// 组装发给 /chat 的文字历史：图片消息整轮不参与文字上下文
function buildTextHistory() {
  const history = []
  for (const m of messages.value) {
    if (m.role === 'user') {
      if (m.image || !m.text) continue
      history.push({ role: 'user', content: m.text })
    } else {
      if (m.imageMode || !m.text || m.state !== 'done') continue
      history.push({ role: 'assistant', content: m.text })
    }
  }
  return history
}

// ============================================================
// 交互：重新生成 / 复制 / 新对话 / 停止 / 快捷提问
// ============================================================
const lastMessage = computed(() => messages.value[messages.value.length - 1] || null)
function isLastAssistant(m) {
  return m.role === 'assistant' && !sending.value && lastMessage.value && lastMessage.value.id === m.id && !m.imageMode
}

async function regenerate() {
  if (sending.value) return
  const last = lastMessage.value
  if (!last || last.role !== 'assistant' || last.imageMode) return

  messages.value.pop() // 删掉旧回答，重新生成一份
  const ai = {
    id: uid(),
    role: 'assistant',
    text: '',
    thinking: '',
    imageMode: false,
    state: 'loading',
    open: true,
    error: false,
  }
  messages.value.push(ai)
  sending.value = true
  lastMode.value = 'text'
  stoppedByUser = false
  scrollBottom(true)
  try {
    await askText(ai)
  } catch (e) {
    ai.error = true
    ai.text = ai.text ? ai.text + '\n' + friendlyError(e) : friendlyError(e)
  } finally {
    ai.state = 'done'
    sending.value = false
    stopFn = null
    scrollBottom(true)
  }
}

function stopGenerate() {
  if (stopFn) stopFn()
}

async function copyText(m) {
  try {
    await navigator.clipboard.writeText(m.text || '')
    flash('已复制回答')
  } catch (_) {
    flash('复制失败，请手动选择文本复制')
  }
}

function newChat() {
  if (sending.value) return
  messages.value = []
  removeAttach()
  input.value = ''
  resizeInput()
  scrollBottom(false)
}

function useSuggestion(s) {
  input.value = s.prompt
  resizeInput()
  send()
}

function onKeydown(e) {
  // Enter 发送，Shift+Enter 换行；中文输入法组词期间不触发
  if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) {
    e.preventDefault()
    send()
  }
}

function friendlyError(e) {
  if (e && e.name === 'AbortError') {
    return stoppedByUser ? '已停止生成。' : '请求超时或已中断，请重试。'
  }
  const msg = String((e && e.message) || e)
  if (/failed to fetch|fetch failed|networkerror|load failed|connrefused/i.test(msg)) {
    return '无法连接后端服务。请确认已启动：cd fastapi_server && uv run python main.py'
  }
  return '出错了：' + msg
}

// ============================================================
// 初始化
// ============================================================
onMounted(checkServer)
</script>

<style>
/* ============ 全局 ============ */
* {
  box-sizing: border-box;
}
html,
body,
#app {
  height: 100%;
}
body {
  margin: 0;
  background: #f5f6f8;
  color: #1d2129;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC',
    'Hiragino Sans GB', 'Microsoft YaHei', 'Helvetica Neue', Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
}
button {
  font-family: inherit;
  cursor: pointer;
  border: none;
  background: none;
  color: inherit;
}
code {
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: 0.92em;
  background: rgba(0, 0, 0, 0.06);
  border-radius: 4px;
  padding: 0.12em 0.4em;
}
svg {
  fill: none;
  stroke: currentColor;
  stroke-width: 1.8;
  stroke-linecap: round;
  stroke-linejoin: round;
  vertical-align: -0.2em;
}

/* ============ 整体布局 ============ */
.app {
  height: 100%;
  display: flex;
  flex-direction: column;
}

/* ============ 顶部栏 ============ */
.top {
  flex: none;
  background: rgba(255, 255, 255, 0.86);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid #e7e8ea;
}
.top-inner {
  max-width: 880px;
  margin: 0 auto;
  height: 56px;
  padding: 0 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}
.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}
.logo {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  display: grid;
  place-items: center;
  background: linear-gradient(135deg, #5b7cff 0%, #4d6bfe 55%, #3f56e8 100%);
  box-shadow: 0 4px 10px rgba(77, 107, 254, 0.28);
  flex: none;
}
.brand-name {
  font-size: 17px;
  font-weight: 700;
  letter-spacing: -0.2px;
  display: flex;
  align-items: center;
  gap: 8px;
  white-space: nowrap;
}
.brand-tag {
  font-style: normal;
  font-size: 11px;
  font-weight: 500;
  color: #4d6bfe;
  background: #eef1ff;
  border: 1px solid #dbe2ff;
  border-radius: 999px;
  padding: 2px 8px;
  line-height: 1.4;
}
.top-right {
  display: flex;
  align-items: center;
  gap: 12px;
}
.status {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #8a919f;
  background: #fff;
  border: 1px solid #e7e8ea;
  border-radius: 999px;
  padding: 4px 12px;
  white-space: nowrap;
}
.status .dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #c9cdd4;
}
.status.checking .dot {
  background: #f59e0b;
  animation: blink 1s infinite;
}
.status.ok {
  color: #16a34a;
}
.status.ok .dot {
  background: #22c55e;
}
.status.bad {
  color: #dc2626;
  border-color: #fecaca;
  background: #fef2f2;
}
.status.bad .dot {
  background: #ef4444;
}
@keyframes blink {
  50% {
    opacity: 0.3;
  }
}
.btn-retry {
  font-size: 12px;
  color: #dc2626;
  background: #fff;
  border: 1px solid #fecaca;
  border-radius: 8px;
  padding: 4px 10px;
}
.btn-retry:hover {
  background: #fef2f2;
}
.btn-new {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  font-weight: 600;
  color: #fff;
  background: linear-gradient(135deg, #5b7cff, #4d6bfe);
  border-radius: 10px;
  padding: 7px 14px;
  box-shadow: 0 4px 12px rgba(77, 107, 254, 0.25);
  transition: transform 0.12s, box-shadow 0.12s;
}
.btn-new:hover {
  transform: translateY(-1px);
  box-shadow: 0 6px 16px rgba(77, 107, 254, 0.32);
}

/* ============ 消息滚动区 ============ */
.thread {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  scroll-behavior: auto;
}
.thread::-webkit-scrollbar {
  width: 8px;
}
.thread::-webkit-scrollbar-thumb {
  background: #d4d6dc;
  border-radius: 4px;
}

/* ---------- 空状态 ---------- */
.hero {
  max-width: 760px;
  margin: 0 auto;
  padding: 56px 24px 24px;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}
.hero-logo {
  width: 84px;
  height: 84px;
  border-radius: 24px;
  display: grid;
  place-items: center;
  background: linear-gradient(135deg, #6d8bff 0%, #4d6bfe 60%, #3450e0 100%);
  box-shadow: 0 12px 30px rgba(77, 107, 254, 0.3);
  margin-bottom: 24px;
}
.hero-title {
  margin: 0 0 10px;
  font-size: 28px;
  font-weight: 700;
  letter-spacing: -0.5px;
}
.hero-sub {
  margin: 0 0 30px;
  font-size: 14px;
  line-height: 1.9;
  color: #6b7280;
}
.hero-sub code {
  color: #4d6bfe;
  background: #eef1ff;
}
.hero-actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 12px;
  width: 100%;
}
.starter {
  flex: 1 1 220px;
  max-width: 320px;
  display: flex;
  align-items: center;
  gap: 12px;
  text-align: left;
  font-size: 14px;
  color: #374151;
  background: #fff;
  border: 1px solid #e7e8ea;
  border-radius: 14px;
  padding: 14px 16px;
  transition: border-color 0.15s, box-shadow 0.15s, transform 0.15s;
}
.starter:hover {
  border-color: #b9c8ff;
  box-shadow: 0 6px 18px rgba(77, 107, 254, 0.1);
  transform: translateY(-2px);
}
.starter-icon {
  width: 30px;
  height: 30px;
  flex: none;
  border-radius: 9px;
  display: grid;
  place-items: center;
  color: #4d6bfe;
  background: #eef1ff;
}
.starter-upload {
  color: #0f766e;
}
.starter-upload .starter-icon {
  color: #0d9488;
  background: #ecfdf5;
}

/* ---------- 消息列表 ---------- */
.msgs {
  max-width: 860px;
  margin: 0 auto;
  padding: 24px 20px 40px;
}
.msg {
  display: flex;
  padding: 10px 0;
}
.msg.user {
  justify-content: flex-end;
}
.user-body {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 8px;
  max-width: 84%;
}
.bubble {
  background: #eceef1;
  color: #1d2129;
  border-radius: 18px;
  border-bottom-right-radius: 6px;
  padding: 10px 16px;
  font-size: 15px;
  line-height: 1.7;
  white-space: pre-wrap;
  word-break: break-word;
  max-width: 100%;
}
.user-media {
  max-width: 260px;
  border-radius: 14px;
  overflow: hidden;
  border: 1px solid #e7e8ea;
  background: #fff;
}
.user-media img {
  display: block;
  width: 100%;
  max-height: 220px;
  object-fit: cover;
}
.user-media-meta {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 10px;
  font-size: 12px;
  color: #8a919f;
}
.user-media-meta svg {
  color: #4d6bfe;
}

.ai-body {
  display: flex;
  gap: 12px;
  width: 100%;
  max-width: 100%;
}
.ai-logo {
  width: 30px;
  height: 30px;
  flex: none;
  margin-top: 2px;
  border-radius: 9px;
  display: grid;
  place-items: center;
  background: linear-gradient(135deg, #6d8bff, #4d6bfe 70%, #3450e0);
}
.ai-main {
  flex: 1;
  min-width: 0;
}
.md {
  font-size: 15px;
  line-height: 1.85;
  word-break: break-word;
}
.md > :first-child {
  margin-top: 0;
}
.md > :last-child {
  margin-bottom: 0;
}
.md p {
  margin: 0.6em 0;
}
.md h1,
.md h2,
.md h3,
.md h4 {
  margin: 1em 0 0.5em;
  line-height: 1.4;
  font-weight: 600;
}
.md h1 { font-size: 1.35em; }
.md h2 { font-size: 1.2em; }
.md h3 { font-size: 1.1em; }
.md ul,
.md ol {
  margin: 0.5em 0;
  padding-left: 1.5em;
}
.md li {
  margin: 0.25em 0;
}
.md li::marker {
  color: #4d6bfe;
}
.md pre {
  background: #f6f8fa;
  border: 1px solid #eaecf0;
  border-radius: 12px;
  padding: 14px 16px;
  overflow-x: auto;
  font-size: 13px;
  line-height: 1.6;
}
.md pre code {
  background: none;
  padding: 0;
  font-size: inherit;
}
.md :not(pre) > code {
  background: #eef0f3;
  color: #4763cf;
  border-radius: 5px;
  padding: 0.15em 0.45em;
  font-size: 0.88em;
}
.md blockquote {
  margin: 0.8em 0;
  padding: 4px 14px;
  border-left: 3px solid #4d6bfe;
  background: #f4f6ff;
  border-radius: 0 8px 8px 0;
  color: #4b5563;
}
.md table {
  border-collapse: collapse;
  margin: 0.8em 0;
  width: 100%;
  display: block;
  overflow-x: auto;
}
.md th,
.md td {
  border: 1px solid #e5e7eb;
  padding: 7px 12px;
  font-size: 14px;
}
.md th {
  background: #f6f8fa;
  font-weight: 600;
}
.md a {
  color: #4d6bfe;
  text-decoration: none;
}
.md a:hover {
  text-decoration: underline;
}
.md hr {
  border: none;
  border-top: 1px solid #e7e8ea;
  margin: 1.2em 0;
}

/* ---------- 深度思考 ---------- */
.think {
  margin-bottom: 8px;
}
.think-bar {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  font-size: 13px;
  color: #6b7280;
  background: #f3f4f6;
  border: 1px solid #e7e8ea;
  border-radius: 999px;
  padding: 5px 12px;
  transition: background 0.15s, border-color 0.15s;
}
.think-bar:hover {
  background: #eef1ff;
  border-color: #c9d4ff;
  color: #4d6bfe;
}
.spark {
  color: #f59e0b;
  fill: currentColor;
  stroke: none;
}
.think-label {
  font-weight: 600;
}
.think-live {
  font-size: 11px;
  color: #4d6bfe;
  animation: blink 1.2s infinite;
}
.chev {
  transition: transform 0.2s;
}
.chev.rot {
  transform: rotate(180deg);
}
.think-text {
  margin-top: 8px;
  background: #fafafa;
  border-left: 2px solid #d7dbee;
  border-radius: 0 10px 10px 0;
  padding: 12px 16px;
  font-size: 13px;
  line-height: 1.8;
  color: #6b7280;
  white-space: pre-wrap;
  word-break: break-word;
  max-height: 320px;
  overflow-y: auto;
}

/* ---------- 生成中 / 错误 ---------- */
.pending {
  display: inline-flex;
  align-items: center;
  gap: 12px;
  padding: 6px 2px;
}
.pending-text {
  font-size: 14px;
  color: #9aa1ac;
}
.typing {
  display: inline-flex;
  gap: 4px;
}
.typing i {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #4d6bfe;
  animation: bounce 1.2s infinite ease-in-out;
}
.typing i:nth-child(2) {
  animation-delay: 0.15s;
}
.typing i:nth-child(3) {
  animation-delay: 0.3s;
}
@keyframes bounce {
  0%,
  60%,
  100% {
    transform: translateY(0);
    opacity: 0.4;
  }
  30% {
    transform: translateY(-5px);
    opacity: 1;
  }
}
.ai-error {
  color: #dc2626;
  background: #fef2f2;
  border: 1px solid #fecaca;
  border-radius: 12px;
  padding: 12px 16px;
  font-size: 14px;
  line-height: 1.7;
  white-space: pre-wrap;
  word-break: break-word;
}
.ai-void {
  color: #9aa1ac;
  font-size: 13px;
}

/* ---------- 操作按钮 ---------- */
.ops {
  display: flex;
  gap: 6px;
  margin-top: 8px;
}
.op {
  width: 28px;
  height: 28px;
  border-radius: 8px;
  display: grid;
  place-items: center;
  color: #8a919f;
  transition: background 0.15s, color 0.15s;
}
.op:hover {
  background: #eef1ff;
  color: #4d6bfe;
}

/* ============ 底部输入区 ============ */
.dock {
  flex: none;
  padding: 6px 16px 14px;
  background: linear-gradient(180deg, rgba(245, 246, 248, 0), #f5f6f8 26%);
}
.warn {
  max-width: 860px;
  margin: 0 auto 10px;
  display: flex;
  align-items: center;
  gap: 8px;
  background: #fff7ed;
  border: 1px solid #fed7aa;
  color: #b45309;
  font-size: 13px;
  border-radius: 12px;
  padding: 8px 14px;
}
.warn code {
  background: rgba(180, 83, 9, 0.1);
}
.warn button {
  margin-left: auto;
  flex: none;
  color: #fff;
  background: #f59e0b;
  border-radius: 8px;
  padding: 4px 12px;
  font-size: 12px;
  font-weight: 600;
}
.warn button:hover {
  background: #d97706;
}

.composer {
  max-width: 860px;
  margin: 0 auto;
  background: #fff;
  border: 1px solid #e4e6eb;
  border-radius: 20px;
  box-shadow: 0 10px 30px rgba(17, 24, 39, 0.06);
  padding: 10px 14px 10px;
  transition: border-color 0.15s, box-shadow 0.15s;
}
.composer:focus-within {
  border-color: #b9c8ff;
  box-shadow: 0 10px 34px rgba(77, 107, 254, 0.1);
}

/* 路由提示 */
.routebar {
  min-height: 22px;
  margin-bottom: 2px;
  display: flex;
  align-items: center;
}
.pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 11px;
  color: #8a919f;
  background: #f6f7f9;
  border: 1px solid #ebedf0;
  border-radius: 999px;
  padding: 2px 10px;
  line-height: 1.6;
}
.pill.on {
  color: #4d6bfe;
  background: #eef1ff;
  border-color: #d3dcff;
}
.pill .spinner {
  animation: spin 1.1s linear infinite;
  transform-origin: 50% 50%;
}
@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

/* 图片预览 */
.preview {
  display: flex;
  align-items: center;
  gap: 12px;
  background: #fafafa;
  border: 1px solid #ebedf0;
  border-radius: 12px;
  padding: 8px 12px;
  margin-bottom: 8px;
}
.preview-img {
  width: 48px;
  height: 48px;
  flex: none;
  border-radius: 8px;
  overflow: hidden;
  background: #fff;
  border: 1px solid #e7e8ea;
}
.preview-img img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}
.preview-info {
  flex: 1;
  min-width: 0;
}
.preview-name {
  margin: 0;
  font-size: 13px;
  color: #374151;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.preview-size {
  margin: 2px 0 0;
  font-size: 11px;
  color: #9aa1ac;
}
.preview-x {
  width: 26px;
  height: 26px;
  flex: none;
  border-radius: 50%;
  display: grid;
  place-items: center;
  color: #8a919f;
}
.preview-x:hover {
  background: #fee2e2;
  color: #dc2626;
}

/* 输入框 */
.input {
  width: 100%;
  border: none;
  outline: none;
  resize: none;
  font-family: inherit;
  font-size: 15px;
  line-height: 1.7;
  color: #1d2129;
  background: transparent;
  padding: 6px 2px 2px;
  max-height: 220px;
}
.input::placeholder {
  color: #a8adb8;
}

/* 工具栏 */
.tools {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: 8px;
  border-top: 1px solid #f1f2f4;
  margin-top: 4px;
}
.tools-left {
  display: flex;
  align-items: center;
  gap: 10px;
}
.tool {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  display: grid;
  place-items: center;
  color: #8a919f;
  transition: background 0.15s, color 0.15s;
}
.tool:hover {
  background: #eef1ff;
  color: #4d6bfe;
}
.tool.on {
  color: #4d6bfe;
  background: #eef1ff;
}
.tools-hint {
  font-size: 12px;
  color: #b3b8c2;
  user-select: none;
}
.send {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  color: #fff;
  background: linear-gradient(135deg, #5b7cff, #4d6bfe);
  box-shadow: 0 4px 12px rgba(77, 107, 254, 0.3);
  transition: transform 0.12s, opacity 0.15s, box-shadow 0.15s;
}
.send:hover {
  transform: translateY(-1px) scale(1.04);
  box-shadow: 0 6px 16px rgba(77, 107, 254, 0.38);
}
.send.off {
  background: #d4d6dc;
  box-shadow: none;
  cursor: not-allowed;
}
.send-stop {
  background: #ef4444;
  box-shadow: 0 4px 12px rgba(239, 68, 68, 0.3);
}
.send-stop:hover {
  box-shadow: 0 6px 16px rgba(239, 68, 68, 0.4);
}

/* 页脚说明 */
.legal {
  max-width: 860px;
  margin: 10px auto 0;
  text-align: center;
  font-size: 12px;
  color: #9aa1ac;
  line-height: 1.6;
}
.legal code {
  background: rgba(0, 0, 0, 0.05);
}

/* ============ 轻提示 ============ */
.toast {
  position: fixed;
  left: 50%;
  bottom: 24px;
  transform: translateX(-50%);
  background: rgba(29, 33, 41, 0.92);
  color: #fff;
  font-size: 13px;
  border-radius: 10px;
  padding: 9px 18px;
  z-index: 999;
  pointer-events: none;
}
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

/* ============ 响应式 ============ */
@media (max-width: 640px) {
  .top-inner {
    padding: 0 12px;
  }
  .brand-tag,
  .status {
    display: none;
  }
  .hero {
    padding: 36px 16px 12px;
  }
  .hero-title {
    font-size: 22px;
  }
  .msgs {
    padding: 12px 12px 24px;
  }
  .bubble {
    max-width: 92%;
  }
  .dock {
    padding: 4px 8px 8px;
  }
  .tools-hint {
    display: none;
  }
}
</style>
