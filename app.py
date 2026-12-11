import io
import json
import os
from flask import Flask, jsonify, render_template_string, request
from openai import OpenAI

app = Flask(__name__)

HTML_PAGE = """<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>AI 가짜 전화 예약</title>
  <style>
    :root {
      --bg: #0b101b;
      --card: #131b2e;
      --card-border: rgba(255, 255, 255, 0.08);
      --text: #f3f6fc;
      --muted: #94a3b8;
      --accent: #3b82f6;
      --accent-hover: #2563eb;
      --green: #22c55e;
      --red: #ef4444;
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Noto Sans KR", sans-serif;
    }

    body {
      min-height: 100vh;
      background: radial-gradient(circle at top, #172554 0%, var(--bg) 60%);
      color: var(--text);
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 20px;
    }

    .container {
      width: 100%;
      max-width: 440px;
      background: var(--card);
      border: 1px solid var(--card-border);
      border-radius: 24px;
      padding: 28px;
      box-shadow: 0 24px 60px rgba(0, 0, 0, 0.45);
    }

    h1 {
      font-size: 1.4rem;
      font-weight: 700;
      margin-bottom: 6px;
    }

    .subtitle {
      font-size: 0.9rem;
      color: var(--muted);
      margin-bottom: 24px;
      line-height: 1.45;
    }

    .talk-btn {
      width: 100%;
      padding: 16px 20px;
      border: none;
      border-radius: 16px;
      background: var(--accent);
      color: #fff;
      font-size: 1.05rem;
      font-weight: 600;
      cursor: pointer;
      transition: transform 0.12s ease, background 0.2s ease;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 10px;
    }

    .talk-btn:hover {
      background: var(--accent-hover);
    }

    .talk-btn:active {
      transform: scale(0.99);
    }

    .talk-btn.recording {
      background: var(--red);
      animation: pulse 1.2s infinite;
    }

    @keyframes pulse {
      0%, 100% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.5); }
      50% { box-shadow: 0 0 0 12px rgba(239, 68, 68, 0); }
    }

    .status-box {
      margin-top: 18px;
      padding: 14px 16px;
      border-radius: 14px;
      background: rgba(255, 255, 255, 0.03);
      border: 1px solid var(--card-border);
      font-size: 0.9rem;
      color: var(--muted);
      min-height: 52px;
      display: flex;
      align-items: center;
    }

    .info-grid {
      margin-top: 18px;
      display: grid;
      gap: 12px;
    }

    .info-card {
      padding: 14px 16px;
      border-radius: 14px;
      background: rgba(255, 255, 255, 0.03);
      border: 1px solid var(--card-border);
    }

    .info-label {
      font-size: 0.78rem;
      color: var(--muted);
      margin-bottom: 4px;
    }

    .info-value {
      font-size: 1rem;
      font-weight: 600;
      color: var(--text);
      word-break: break-word;
    }

    .countdown-box {
      margin-top: 18px;
      padding: 18px;
      border-radius: 16px;
      background: rgba(59, 130, 246, 0.12);
      border: 1px solid rgba(59, 130, 246, 0.35);
      display: none;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }

    .countdown-box.active {
      display: flex;
    }

    .countdown-time {
      font-size: 1.5rem;
      font-weight: 700;
      font-variant-numeric: tabular-nums;
      color: #93c5fd;
    }

    .cancel-btn {
      padding: 8px 14px;
      border-radius: 10px;
      border: 1px solid rgba(255, 255, 255, 0.18);
      background: transparent;
      color: var(--text);
      font-size: 0.85rem;
      cursor: pointer;
    }

    /* 수신 전화 화면 */
    .call-overlay {
      position: fixed;
      inset: 0;
      background: linear-gradient(180deg, #0f172a 0%, #020617 100%);
      display: none;
      flex-direction: column;
      justify-content: space-between;
      align-items: center;
      padding: 64px 28px 56px;
      z-index: 999;
    }

    .call-overlay.active {
      display: flex;
    }

    .caller-top {
      text-align: center;
    }

    .caller-tag {
      font-size: 0.9rem;
      color: #94a3b8;
      margin-bottom: 10px;
    }

    .caller-name {
      font-size: 2.3rem;
      font-weight: 700;
      margin-bottom: 8px;
    }

    .call-state {
      font-size: 1.05rem;
      color: #cbd5e1;
      font-variant-numeric: tabular-nums;
    }

    .avatar-circle {
      width: 112px;
      height: 112px;
      border-radius: 50%;
      background: rgba(59, 130, 246, 0.18);
      border: 2px solid rgba(147, 197, 253, 0.45);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 2.8rem;
      animation: ringPulse 1.6s infinite;
    }

    @keyframes ringPulse {
      0% { transform: scale(1); box-shadow: 0 0 0 0 rgba(59, 130, 246, 0.4); }
      70% { transform: scale(1.05); box-shadow: 0 0 0 24px rgba(59, 130, 246, 0); }
      100% { transform: scale(1); box-shadow: 0 0 0 0 rgba(59, 130, 246, 0); }
    }

    .call-actions {
      width: 100%;
      max-width: 340px;
      display: flex;
      justify-content: space-around;
      align-items: center;
      gap: 24px;
    }

    .action-wrap {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 10px;
      font-size: 0.9rem;
      color: #e2e8f0;
    }

    .circle-btn {
      width: 68px;
      height: 68px;
      border-radius: 50%;
      border: none;
      color: #fff;
      font-size: 1.5rem;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      transition: transform 0.12s ease;
    }

    .circle-btn:active {
      transform: scale(0.94);
    }

    .btn-accept {
      background: var(--green);
    }

    .btn-decline, .btn-hangup {
      background: var(--red);
    }

    .hidden {
      display: none !important;
    }
  </style>
</head>
<body>
  <div class="container">
    <h1>AI 가짜 전화 예약</h1>
    <p class="subtitle">말하기 버튼을 누르고 예: <strong>"3분 뒤에 엄마한테 전화 오게 해 줘"</strong>라고 말씀해 주세요.</p>

    <button id="talkBtn" class="talk-btn" type="button">
      <span id="btnIcon">🎙️</span>
      <span id="btnText">말하기</span>
    </button>

    <div id="statusBox" class="status-box">대기 중 — 버튼을 누르고 음성 명령을 말해 보세요.</div>

    <div id="countdownBox" class="countdown-box">
      <div>
        <div class="info-label" id="scheduledCallerLabel">예약된 발신자</div>
        <div class="countdown-time" id="countdownDisplay">00:00</div>
      </div>
      <button id="cancelBtn" class="cancel-btn" type="button">예약 취소</button>
    </div>

    <div class="info-grid">
      <div class="info-card">
        <div class="info-label">인식된 음성</div>
        <div class="info-value" id="transcriptText">-</div>
      </div>
      <div class="info-card">
        <div class="info-label">추출된 발신자 및 예약 시간</div>
        <div class="info-value" id="parsedInfoText">-</div>
      </div>
    </div>
  </div>

  <!-- 수신 / 통화 중 화면 -->
  <div id="callOverlay" class="call-overlay" role="dialog" aria-modal="true">
    <div class="caller-top">
      <div class="caller-tag">수신 전화</div>
      <div class="caller-name" id="overlayCallerName">엄마</div>
      <div class="call-state" id="callStateText">전화 오는 중...</div>
    </div>

    <div class="avatar-circle" id="callAvatar">📞</div>

    <div class="call-actions" id="incomingControls">
      <div class="action-wrap">
        <button id="declineBtn" class="circle-btn btn-decline" type="button" aria-label="거절">✕</button>
        <span>거절</span>
      </div>
      <div class="action-wrap">
        <button id="acceptBtn" class="circle-btn btn-accept" type="button" aria-label="수락">✆</button>
        <span>수락</span>
      </div>
    </div>

    <div class="call-actions hidden" id="activeCallControls">
      <div class="action-wrap">
        <button id="hangupBtn" class="circle-btn btn-hangup" type="button" aria-label="종료">☎</button>
        <span>종료</span>
      </div>
    </div>
  </div>

  <script>
    const talkBtn = document.getElementById("talkBtn");
    const btnIcon = document.getElementById("btnIcon");
    const btnText = document.getElementById("btnText");
    const statusBox = document.getElementById("statusBox");
    const transcriptText = document.getElementById("transcriptText");
    const parsedInfoText = document.getElementById("parsedInfoText");
    const countdownBox = document.getElementById("countdownBox");
    const scheduledCallerLabel = document.getElementById("scheduledCallerLabel");
    const countdownDisplay = document.getElementById("countdownDisplay");
    const cancelBtn = document.getElementById("cancelBtn");

    const callOverlay = document.getElementById("callOverlay");
    const overlayCallerName = document.getElementById("overlayCallerName");
    const callStateText = document.getElementById("callStateText");
    const incomingControls = document.getElementById("incomingControls");
    const activeCallControls = document.getElementById("activeCallControls");
    const acceptBtn = document.getElementById("acceptBtn");
    const declineBtn = document.getElementById("declineBtn");
    const hangupBtn = document.getElementById("hangupBtn");

    let mediaRecorder = null;
    let audioChunks = [];
    let isRecording = false;

    let countdownInterval = null;
    let remainingSeconds = 0;
    let currentCaller = "엄마";

    // Web Audio API 벨소리 관리
    let ringAudioCtx = null;
    let ringInterval = null;
    let talkTimerInterval = null;
    let talkSeconds = 0;

    function formatMMSS(sec) {
      const s = Math.max(0, Math.floor(sec));
      const mm = String(Math.floor(s / 60)).padStart(2, "0");
      const ss = String(s % 60).padStart(2, "0");
      return `${mm}:${ss}`;
    }

    function playRingToneBurst() {
      try {
        if (!ringAudioCtx) {
          const AudioCtx = window.AudioContext || window.webkitAudioContext;
          ringAudioCtx = new AudioCtx();
        }
        if (ringAudioCtx.state === "suspended") {
          ringAudioCtx.resume();
        }
        const now = ringAudioCtx.currentTime;
        const osc1 = ringAudioCtx.createOscillator();
        const osc2 = ringAudioCtx.createOscillator();
        const gain = ringAudioCtx.createGain();

        osc1.type = "sine";
        osc2.type = "sine";
        osc1.frequency.setValueAtTime(523.25, now); // C5
        osc2.frequency.setValueAtTime(659.25, now); // E5

        gain.gain.setValueAtTime(0.001, now);
        gain.gain.exponentialRampToValueAtTime(0.14, now + 0.04);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.55);

        osc1.connect(gain);
        osc2.connect(gain);
        gain.connect(ringAudioCtx.destination);

        osc1.start(now);
        osc2.start(now);
        osc1.stop(now + 0.58);
        osc2.stop(now + 0.58);
      } catch (err) {
        console.warn("벨소리 재생 제한:", err);
      }
    }

    function startRingtone() {
      stopRingtone();
      playRingToneBurst();
      ringInterval = setInterval(playRingToneBurst, 1400);
    }

    function stopRingtone() {
      if (ringInterval) {
        clearInterval(ringInterval);
        ringInterval = null;
      }
    }

    function stopTalkTimer() {
      if (talkTimerInterval) {
        clearInterval(talkTimerInterval);
        talkTimerInterval = null;
      }
      talkSeconds = 0;
    }

    function closeCallOverlay(message) {
      stopRingtone();
      stopTalkTimer();
      callOverlay.classList.remove("active");
      incomingControls.classList.remove("hidden");
      activeCallControls.classList.add("hidden");
      if (message) {
        statusBox.textContent = message;
      }
    }

    function triggerIncomingCall(callerName) {
      currentCaller = callerName || "엄마";
      overlayCallerName.textContent = currentCaller;
      callStateText.textContent = "전화 오는 중...";
      incomingControls.classList.remove("hidden");
      activeCallControls.classList.add("hidden");
      callOverlay.classList.add("active");
      statusBox.textContent = `${currentCaller}에게서 전화가 오고 있습니다.`;
      startRingtone();
    }

    function scheduleFakeCall(callerName, delaySeconds) {
      if (countdownInterval) {
        clearInterval(countdownInterval);
        countdownInterval = null;
      }
      const safeDelay = Math.max(1, Number(delaySeconds) || 180);
      remainingSeconds = safeDelay;
      currentCaller = callerName || "엄마";

      scheduledCallerLabel.textContent = `예약 발신자: ${currentCaller}`;
      countdownDisplay.textContent = formatMMSS(remainingSeconds);
      countdownBox.classList.add("active");
      statusBox.textContent = `${safeDelay}초 뒤에 ${currentCaller} 전화가 예약되었습니다.`;

      countdownInterval = setInterval(() => {
        remainingSeconds -= 1;
        countdownDisplay.textContent = formatMMSS(remainingSeconds);
        if (remainingSeconds <= 0) {
          clearInterval(countdownInterval);
          countdownInterval = null;
          countdownBox.classList.remove("active");
          triggerIncomingCall(currentCaller);
        }
      }, 1000);
    }

    cancelBtn.addEventListener("click", () => {
      if (countdownInterval) {
        clearInterval(countdownInterval);
        countdownInterval = null;
      }
      countdownBox.classList.remove("active");
      statusBox.textContent = "예약된 가짜 전화가 취소되었습니다.";
    });

    acceptBtn.addEventListener("click", () => {
      stopRingtone();
      incomingControls.classList.add("hidden");
      activeCallControls.classList.remove("hidden");
      talkSeconds = 0;
      callStateText.textContent = "통화 중 · 00:00";
      statusBox.textContent = `${currentCaller}와 통화 연결됨`;

      talkTimerInterval = setInterval(() => {
        talkSeconds += 1;
        callStateText.textContent = `통화 중 · ${formatMMSS(talkSeconds)}`;
      }, 1000);
    });

    declineBtn.addEventListener("click", () => {
      closeCallOverlay(`${currentCaller}의 전화를 거절했습니다.`);
    });

    hangupBtn.addEventListener("click", () => {
      closeCallOverlay(`${currentCaller}와의 통화를 종료했습니다.`);
    });

    async function startRecording() {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      audioChunks = [];
      mediaRecorder = new MediaRecorder(stream);

      mediaRecorder.ondataavailable = (event) => {
        if (event.data && event.data.size > 0) {
          audioChunks.push(event.data);
        }
      };

      mediaRecorder.onstop = async () => {
        stream.getTracks().forEach((track) => track.stop());
        const audioBlob = new Blob(audioChunks, { type: mediaRecorder.mimeType || "audio/webm" });
        await sendAudioToServer(audioBlob);
      };

      mediaRecorder.start();
      isRecording = true;
      talkBtn.classList.add("recording");
      btnIcon.textContent = "⏹️";
      btnText.textContent = "녹음 완료 (누르기)";
      statusBox.textContent = "음성을 듣는 중입니다... 말씀이 끝나면 버튼을 다시 누르세요.";
    }

    function stopRecording() {
      if (mediaRecorder && isRecording) {
        mediaRecorder.stop();
        isRecording = false;
        talkBtn.classList.remove("recording");
        btnIcon.textContent = "🎙️";
        btnText.textContent = "말하기";
        statusBox.textContent = "OpenAI API로 음성을 인식하고 일정을 분석하는 중...";
      }
    }

    async function sendAudioToServer(blob) {
      const formData = new FormData();
      formData.append("audio", blob, "command.webm");

      try {
        const res = await fetch("/api/schedule-call", {
          method: "POST",
          body: formData
        });
        const data = await res.json();

        if (!res.ok) {
          statusBox.textContent = data.error || "음성 처리 중 오류가 발생했습니다.";
          return;
        }

        transcriptText.textContent = data.transcript || "-";
        const minutesDisplay = (data.delay_seconds / 60).toFixed(1).replace(/\.0$/, "");
        parsedInfoText.textContent = `발신자: ${data.caller_name} / ${data.delay_seconds}초 후 (약 ${minutesDisplay}분 후)`;
        scheduleFakeCall(data.caller_name, data.delay_seconds);
      } catch (err) {
        statusBox.textContent = "서버 통신 오류가 발생했습니다.";
      }
    }

    talkBtn.addEventListener("click", async () => {
      if (!isRecording) {
        try {
          await startRecording();
        } catch (err) {
          statusBox.textContent = "마이크 권한이 필요합니다. 브라우저에서 마이크를 허용해 주세요.";
        }
      } else {
        stopRecording();
      }
    });
  </script>
</body>
</html>
"""


def get_openai_client() -> OpenAI:
    api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY 환경 변수가 설정되어 있지 않습니다.")
    return OpenAI(api_key=api_key)


@app.get("/")
def index():
    return render_template_string(HTML_PAGE)


@app.post("/api/schedule-call")
def schedule_call():
    if "audio" not in request.files:
        return jsonify({"error": "음성 파일이 전송되지 않았습니다."}), 400

    audio_file = request.files["audio"]
    audio_bytes = audio_file.read()
    if not audio_bytes:
        return jsonify({"error": "빈 음성 데이터입니다."}), 400

    try:
        client = get_openai_client()

        buffer = io.BytesIO(audio_bytes)
        buffer.name = audio_file.filename or "command.webm"

        transcription = client.audio.transcriptions.create(
            model="gpt-4o-mini-transcribe",
            file=buffer,
        )
        transcript = (transcription.text or "").strip()
        if not transcript:
            return jsonify({"error": "음성을 인식하지 못했습니다. 다시 말씀해 주세요."}), 400

        extraction = client.responses.create(
            model="gpt-4o-mini",
            input=[
                {
                    "role": "system",
                    "content": (
                        "사용자의 가짜 전화 예약 음성 인식 텍스트에서 발신자 이름(caller_name)과 "
                        "예약 대기 시간(delay_seconds, 정수 초 단위)을 추출하세요. "
                        "예: '3분 뒤에 엄마한테 전화 오게 해 줘' -> caller_name: '엄마', delay_seconds: 180. "
                        "시간이 명시되지 않았으면 기본값 10초(10), 발신자가 없으면 '알 수 없음'으로 반환하세요. "
                        "반드시 JSON 객체만 출력하세요."
                    ),
                },
                {
                    "role": "user",
                    "content": transcript,
                },
            ],
            text={
                "format": {
                    "type": "json_schema",
                    "name": "fake_call_schedule",
                    "strict": True,
                    "schema": {
                        "type": "object",
                        "properties": {
                            "caller_name": {"type": "string"},
                            "delay_seconds": {"type": "integer", "minimum": 1, "maximum": 86400},
                        },
                        "required": ["caller_name", "delay_seconds"],
                        "additionalProperties": False,
                    },
                }
            },
        )

        parsed = json.loads(extraction.output_text)
        caller_name = (parsed.get("caller_name") or "엄마").strip()
        delay_seconds = int(parsed.get("delay_seconds") or 180)

        return jsonify({
            "transcript": transcript,
            "caller_name": caller_name,
            "delay_seconds": delay_seconds,
        })

    except RuntimeError as e:
        return jsonify({"error": str(e)}), 500
    except Exception as e:
        return jsonify({"error": f"처리 중 오류가 발생했습니다: {str(e)}"}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
