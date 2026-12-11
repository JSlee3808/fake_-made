import base64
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

    .call-overlay {
      position: fixed;
      inset: 0;
      background: linear-gradient(180deg, #0f172a 0%, #020617 100%);
      display: none;
      flex-direction: column;
      justify-content: space-between;
      align-items: center;
      padding: 52px 24px 44px;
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
      margin-bottom: 8px;
    }

    .caller-name {
      font-size: 2.2rem;
      font-weight: 700;
      margin-bottom: 6px;
    }

    .call-state {
      font-size: 1rem;
      color: #cbd5e1;
      font-variant-numeric: tabular-nums;
    }

    .avatar-circle {
      width: 104px;
      height: 104px;
      border-radius: 50%;
      background: rgba(59, 130, 246, 0.18);
      border: 2px solid rgba(147, 197, 253, 0.45);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 2.6rem;
      animation: ringPulse 1.6s infinite;
    }

    @keyframes ringPulse {
      0% { transform: scale(1); box-shadow: 0 0 0 0 rgba(59, 130, 246, 0.4); }
      70% { transform: scale(1.05); box-shadow: 0 0 0 24px rgba(59, 130, 246, 0); }
      100% { transform: scale(1); box-shadow: 0 0 0 0 rgba(59, 130, 246, 0); }
    }

    .call-chat-panel {
      width: 100%;
      max-width: 400px;
      display: flex;
      flex-direction: column;
      gap: 10px;
      margin: 12px 0;
    }

    .chat-log {
      max-height: 185px;
      overflow-y: auto;
      padding: 12px 14px;
      border-radius: 16px;
      background: rgba(255, 255, 255, 0.05);
      border: 1px solid rgba(255, 255, 255, 0.08);
      display: flex;
      flex-direction: column;
      gap: 8px;
      font-size: 0.9rem;
    }

    .chat-msg {
      padding: 8px 12px;
      border-radius: 12px;
      line-height: 1.4;
      max-width: 86%;
      word-break: break-word;
    }

    .chat-msg.caller {
      align-self: flex-start;
      background: rgba(59, 130, 246, 0.22);
      color: #e0f2fe;
    }

    .chat-msg.user {
      align-self: flex-end;
      background: rgba(34, 197, 94, 0.22);
      color: #dcfce7;
    }

    .quick-replies {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      justify-content: center;
    }

    .quick-chip {
      padding: 6px 11px;
      border-radius: 999px;
      border: 1px solid rgba(255, 255, 255, 0.16);
      background: rgba(255, 255, 255, 0.06);
      color: #e2e8f0;
      font-size: 0.8rem;
      cursor: pointer;
    }

    .quick-chip:hover {
      background: rgba(59, 130, 246, 0.25);
    }

    .reply-bar {
      display: flex;
      gap: 8px;
      align-items: center;
    }

    .reply-input {
      flex: 1;
      padding: 11px 14px;
      border-radius: 12px;
      border: 1px solid rgba(255, 255, 255, 0.16);
      background: rgba(15, 23, 42, 0.85);
      color: #fff;
      font-size: 0.92rem;
      outline: none;
    }

    .reply-input::placeholder {
      color: #64748b;
    }

    .icon-action-btn {
      padding: 11px 14px;
      border-radius: 12px;
      border: none;
      background: var(--accent);
      color: #fff;
      font-size: 0.9rem;
      font-weight: 600;
      cursor: pointer;
      white-space: nowrap;
    }

    .icon-action-btn.recording {
      background: var(--red);
      animation: pulse 1.2s infinite;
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
      gap: 8px;
      font-size: 0.88rem;
      color: #e2e8f0;
    }

    .circle-btn {
      width: 66px;
      height: 66px;
      border-radius: 50%;
      border: none;
      color: #fff;
      font-size: 1.45rem;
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

  <div id="callOverlay" class="call-overlay" role="dialog" aria-modal="true">
    <div class="caller-top">
      <div class="caller-tag" id="callerTag">수신 전화</div>
      <div class="caller-name" id="overlayCallerName">엄마</div>
      <div class="call-state" id="callStateText">전화 오는 중...</div>
    </div>

    <div class="avatar-circle" id="callAvatar">📞</div>

    <div class="call-chat-panel hidden" id="callChatPanel">
      <div class="chat-log" id="chatLog"></div>
      <div class="quick-replies" id="quickReplies">
        <button type="button" class="quick-chip" data-text="네, 지금 바로 나갈게요!">네, 지금 바로 나갈게요!</button>
        <button type="button" class="quick-chip" data-text="알겠어요, 잠깐만 기다려 주세요.">알겠어요, 잠깐만요</button>
        <button type="button" class="quick-chip" data-text="어, 무슨 일 있어요?">무슨 일 있어요?</button>
      </div>
      <div class="reply-bar">
        <button type="button" id="voiceReplyBtn" class="icon-action-btn" title="음성으로 답변">🎙️ 말하기</button>
        <input type="text" id="replyInput" class="reply-input" placeholder="간단히 답변 입력..." />
        <button type="button" id="sendReplyBtn" class="icon-action-btn">전송</button>
      </div>
    </div>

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
    const callerTag = document.getElementById("callerTag");
    const overlayCallerName = document.getElementById("overlayCallerName");
    const callStateText = document.getElementById("callStateText");
    const callAvatar = document.getElementById("callAvatar");
    const callChatPanel = document.getElementById("callChatPanel");
    const chatLog = document.getElementById("chatLog");
    const quickReplies = document.getElementById("quickReplies");
    const voiceReplyBtn = document.getElementById("voiceReplyBtn");
    const replyInput = document.getElementById("replyInput");
    const sendReplyBtn = document.getElementById("sendReplyBtn");

    const incomingControls = document.getElementById("incomingControls");
    const activeCallControls = document.getElementById("activeCallControls");
    const acceptBtn = document.getElementById("acceptBtn");
    const declineBtn = document.getElementById("declineBtn");
    const hangupBtn = document.getElementById("hangupBtn");

    let mediaRecorder = null;
    let audioChunks = [];
    let isRecording = false;

    let replyRecorder = null;
    let replyChunks = [];
    let isReplyRecording = false;

    let countdownInterval = null;
    let remainingSeconds = 0;
    let currentCaller = "엄마";
    let callHistory = [];
    let currentVoiceAudio = null;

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
        osc1.frequency.setValueAtTime(523.25, now);
        osc2.frequency.setValueAtTime(659.25, now);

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

    function stopVoicePlayback() {
      if (currentVoiceAudio) {
        currentVoiceAudio.pause();
        currentVoiceAudio = null;
      }
      if ("speechSynthesis" in window) {
        window.speechSynthesis.cancel();
      }
    }

    function appendChatMessage(role, text) {
      const div = document.createElement("div");
      div.className = `chat-msg ${role}`;
      div.textContent = role === "caller" ? `${currentCaller}: ${text}` : `나: ${text}`;
      chatLog.appendChild(div);
      chatLog.scrollTop = chatLog.scrollHeight;
    }

    function playCallerSpeech(text, audioBase64) {
      stopVoicePlayback();
      if (audioBase64) {
        currentVoiceAudio = new Audio(`data:audio/mp3;base64,${audioBase64}`);
        currentVoiceAudio.play().catch(() => {});
        return;
      }
      if ("speechSynthesis" in window) {
        const utter = new SpeechSynthesisUtterance(text);
        utter.lang = "ko-KR";
        window.speechSynthesis.speak(utter);
      }
    }

    function closeCallOverlay(message) {
      stopRingtone();
      stopTalkTimer();
      stopVoicePlayback();
      if (replyRecorder && isReplyRecording) {
        replyRecorder.stop();
        isReplyRecording = false;
      }
      callOverlay.classList.remove("active");
      callChatPanel.classList.add("hidden");
      callAvatar.classList.remove("hidden");
      incomingControls.classList.remove("hidden");
      activeCallControls.classList.add("hidden");
      if (message) {
        statusBox.textContent = message;
      }
    }

    function triggerIncomingCall(callerName) {
      currentCaller = callerName || "엄마";
      callerTag.textContent = "수신 전화";
      overlayCallerName.textContent = currentCaller;
      callStateText.textContent = "전화 오는 중...";
      callAvatar.classList.remove("hidden");
      callChatPanel.classList.add("hidden");
      chatLog.innerHTML = "";
      callHistory = [];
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

    async function sendReplyTurn({ text = "", audioBlob = null }) {
      const formData = new FormData();
      formData.append("caller_name", currentCaller);
      formData.append("history", JSON.stringify(callHistory));
      if (text) {
        formData.append("user_text", text);
      }
      if (audioBlob) {
        formData.append("audio", audioBlob, "reply");
        formData.append("mime_type", audioBlob.type || "");
      }

      try {
        const res = await fetch("/api/call-reply", {
          method: "POST",
          body: formData
        });
        const data = await res.json();
        if (!res.ok) {
          appendChatMessage("caller", data.error || "잠시만요, 잘 안 들려요.");
          return;
        }

        if (data.user_transcript) {
          appendChatMessage("user", data.user_transcript);
          callHistory.push({ role: "user", content: data.user_transcript });
        }

        if (data.caller_reply) {
          appendChatMessage("caller", data.caller_reply);
          callHistory.push({ role: "assistant", content: data.caller_reply });
          playCallerSpeech(data.caller_reply, data.audio_base64);
        }
      } catch (err) {
        appendChatMessage("caller", "연결이 잠시 고르지 않네, 다시 말해 줄래?");
      }
    }

    acceptBtn.addEventListener("click", async () => {
      stopRingtone();
      callerTag.textContent = "통화 연결됨";
      incomingControls.classList.add("hidden");
      callAvatar.classList.add("hidden");
      callChatPanel.classList.remove("hidden");
      activeCallControls.classList.remove("hidden");

      talkSeconds = 0;
      callStateText.textContent = "통화 중 · 00:00";
      statusBox.textContent = `${currentCaller}와 통화 연결됨`;

      talkTimerInterval = setInterval(() => {
        talkSeconds += 1;
        callStateText.textContent = `통화 중 · ${formatMMSS(talkSeconds)}`;
      }, 1000);

      await sendReplyTurn({ text: "(전화를 막 받음)" });
    });

    declineBtn.addEventListener("click", () => {
      closeCallOverlay(`${currentCaller}의 전화를 거절했습니다.`);
    });

    hangupBtn.addEventListener("click", () => {
      closeCallOverlay(`${currentCaller}와의 통화를 종료했습니다.`);
    });

    quickReplies.addEventListener("click", (e) => {
      const btn = e.target.closest(".quick-chip");
      if (!btn) return;
      const msg = btn.getAttribute("data-text");
      if (msg) {
        sendReplyTurn({ text: msg });
      }
    });

    function handleTextReply() {
      const msg = replyInput.value.trim();
      if (!msg) return;
      replyInput.value = "";
      sendReplyTurn({ text: msg });
    }

    sendReplyBtn.addEventListener("click", handleTextReply);
    replyInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        handleTextReply();
      }
    });

    voiceReplyBtn.addEventListener("click", async () => {
      if (!isReplyRecording) {
        try {
          stopVoicePlayback();
          const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
          replyChunks = [];
          replyRecorder = new MediaRecorder(stream);

          replyRecorder.ondataavailable = (ev) => {
            if (ev.data && ev.data.size > 0) {
              replyChunks.push(ev.data);
            }
          };

          replyRecorder.onstop = async () => {
            stream.getTracks().forEach((track) => track.stop());
            const mime = replyRecorder.mimeType || "audio/webm";
            const blob = new Blob(replyChunks, { type: mime });
            await sendReplyTurn({ audioBlob: blob });
          };

          replyRecorder.start();
          isReplyRecording = true;
          voiceReplyBtn.classList.add("recording");
          voiceReplyBtn.textContent = "⏹️ 완료";
        } catch (err) {
          appendChatMessage("caller", "마이크 권한이 없어서 목소리가 안 들려요.");
        }
      } else {
        replyRecorder.stop();
        isReplyRecording = false;
        voiceReplyBtn.classList.remove("recording");
        voiceReplyBtn.textContent = "🎙️ 말하기";
      }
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
        const mime = mediaRecorder.mimeType || "audio/webm";
        const audioBlob = new Blob(audioChunks, { type: mime });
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
      formData.append("audio", blob, "command");
      formData.append("mime_type", blob.type || "");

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


def detect_extension(mime_type: str, filename: str = "") -> str:
    m = (mime_type or "").lower()
    if "mp4" in m or "m4a" in m or "aac" in m:
        return ".mp4"
    if "ogg" in m or "opus" in m:
        return ".ogg"
    if "wav" in m:
        return ".wav"
    if "mpeg" in m or "mp3" in m:
        return ".mp3"
    if "webm" in m:
        return ".webm"
    _, ext = os.path.splitext(filename or "")
    return ext if ext in {".webm", ".mp4", ".m4a", ".ogg", ".wav", ".mp3"} else ".webm"


@app.get("/")
def index():
    return render_template_string(HTML_PAGE)


@app.post("/api/schedule-call")
def schedule_call():
    if "audio" not in request.files:
        return jsonify({"error": "음성 파일이 전송되지 않았습니다."}), 400

    audio_file = request.files["audio"]
    audio_bytes = audio_file.read()
    mime_type = (request.form.get("mime_type") or audio_file.mimetype or "").strip()

    if not audio_bytes or len(audio_bytes) < 1024:
        return jsonify({"error": "녹음 데이터가 너무 짧거나 비어 있습니다. 1초 이상 말씀해 주세요."}), 400

    try:
        client = get_openai_client()
        ext = detect_extension(mime_type, audio_file.filename)

        buffer = io.BytesIO(audio_bytes)
        buffer.name = f"command{ext}"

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


@app.post("/api/call-reply")
def call_reply():
    caller_name = (request.form.get("caller_name") or "엄마").strip()
    user_text = (request.form.get("user_text") or "").strip()
    raw_history = request.form.get("history") or "[]"

    try:
        history = json.loads(raw_history)
        if not isinstance(history, list):
            history = []
    except Exception:
        history = []

    try:
        client = get_openai_client()
        user_transcript = ""

        if "audio" in request.files:
            audio_file = request.files["audio"]
            audio_bytes = audio_file.read()
            mime_type = (request.form.get("mime_type") or audio_file.mimetype or "").strip()
            if audio_bytes and len(audio_bytes) >= 1024:
                ext = detect_extension(mime_type, audio_file.filename)
                buffer = io.BytesIO(audio_bytes)
                buffer.name = f"reply{ext}"
                transcription = client.audio.transcriptions.create(
                    model="gpt-4o-mini-transcribe",
                    file=buffer,
                )
                user_transcript = (transcription.text or "").strip()
        elif user_text and user_text != "(전화를 막 받음)":
            user_transcript = user_text

        messages = [
            {
                "role": "system",
                "content": (
                    f"당신은 지금 사용자에게 전화를 건 '{caller_name}' 역할을 맡은 AI입니다. "
                    "사용자가 난처한 자리에서 자연스럽게 빠져나오거나 통화하는 척할 수 있도록 "
                    "실제 전화 통화처럼 자연스럽고 짧게(1~2문장 이내) 한국어로 대답하세요. "
                    "전화를 막 받았을 때는 급한 일이나 자연스러운 용건이 있는 것처럼 먼저 말을 건네세요."
                ),
            }
        ]

        for item in history[-6:]:
            role = item.get("role")
            content = item.get("content")
            if role in ("user", "assistant") and content:
                messages.append({"role": role, "content": content})

        if user_text == "(전화를 막 받음)":
            messages.append({
                "role": "user",
                "content": "여보세요? (전화를 방금 받았습니다. 발신자 입장에서 자연스럽게 첫 마디를 해주세요.)",
            })
        elif user_transcript:
            messages.append({"role": "user", "content": user_transcript})
        else:
            return jsonify({"error": "답변 내용을 인식하지 못했습니다."}), 400

        reply_resp = client.responses.create(
            model="gpt-4o-mini",
            input=messages,
        )
        caller_reply = (reply_resp.output_text or "").strip() or "응, 지금 잠깐 통화 가능해? 급한 일이 좀 있어서."

        audio_base64 = ""
        try:
            tts_resp = client.audio.speech.create(
                model="gpt-4o-mini-tts",
                voice="nova",
                input=caller_reply,
                response_format="mp3",
            )
            audio_base64 = base64.b64encode(tts_resp.read()).decode("ascii")
        except Exception:
            audio_base64 = ""

        return jsonify({
            "user_transcript": user_transcript,
            "caller_reply": caller_reply,
            "audio_base64": audio_base64,
        })

    except RuntimeError as e:
        return jsonify({"error": str(e)}), 500
    except Exception as e:
        return jsonify({"error": f"통화 응답 처리 오류: {str(e)}"}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
