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

    /* 수신 및 통화 화면 */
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

    /* 통화 중 대화창 */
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

  <!-- 수신 / 통화 중 화면 -->
  <div id="callOverlay" class="call-overlay" role="dialog" aria-modal="true">
    <div class="caller-top">
      <div class="caller-tag" id="callerTag">수신 전화</div>
      <div class="caller-name" id="overlayCallerName">엄마</div>
      <div class="call-state" id="callStateText">전화 오는 중...</div>
    </div>

    <div class="avatar-circle" id="callAvatar">📞</div>

    <!-- 통화 수락 시 활성화되는 간단 답변 UI -->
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
