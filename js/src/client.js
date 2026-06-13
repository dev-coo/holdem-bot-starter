// WebSocket 봇 클라이언트 — 연결/인증/하트비트/재접속/멀티게임 전담.
// 봇 개발자는 decide(state) 함수 하나만 구현하면 된다.

const WebSocket = require('ws');
const { validate, REASON_TEXT } = require('./validator');

const RECONNECT_DELAY = 3000;

function runBot(decide, opts = {}) {
  const server = opts.server || process.argv[2] || 'ws://localhost:5051/ws';
  const token = opts.token || process.argv[3] || '';
  const name = opts.name || process.argv[4] || 'my-bot';
  const warn = opts.warn !== false;

  if (!token) {
    console.log('API 토큰이 필요합니다: node my_bot.js <server> <token> <name>');
    return;
  }

  function connect() {
    const ws = new WebSocket(server);
    let authed = false;

    ws.on('open', () => {
      ws.send(JSON.stringify({ type: 'auth_bot', api_token: token, bot_name: name }));
    });

    ws.on('message', (data) => {
      let msg;
      try { msg = JSON.parse(data); } catch { return; }
      const t = msg.type;

      if (!authed) {
        if (t === 'auth_ok') {
          authed = true;
          console.log(`[OK] '${name}' 인증 성공 — 대시보드에서 봇을 실행(deploy)하세요`);
        } else {
          console.log('[AUTH FAIL]', msg.reason || msg);
          ws.close();
        }
        return;
      }

      if (t === 'ping') {
        ws.send(JSON.stringify({ type: 'pong' }));
      } else if (t === 'server_shutdown') {
        console.log('[SHUTDOWN]', msg.reason || '');
        ws.close();
        process.exit(0);
      } else if (t === 'action_request') {
        const decision = decide(msg) || { action: 'fold' };
        if (warn) {
          const { ok, reason } = validate(msg, decision, name);
          if (!ok) {
            console.log(`[WARN] 서버가 거부할 액션:`, decision,
              `→ ${REASON_TEXT[reason] || reason}`);
          }
        }
        const out = { type: 'action', room_id: msg.room_id, action: decision.action || 'fold' };
        if ('amount' in decision) out.amount = decision.amount;
        ws.send(JSON.stringify(out));
      } else if (t === 'action_rejected') {
        console.log(`[REJECTED] room ${msg.room_id} 보낸값=`, msg.sent, `사유=${msg.reason}`);
      }
    });

    ws.on('close', () => {
      if (authed) {
        console.log(`[RECONNECT] 연결 끊김. ${RECONNECT_DELAY / 1000}s 후 재접속...`);
        setTimeout(connect, RECONNECT_DELAY);
      }
    });

    ws.on('error', (e) => console.log('[ERROR]', e.message));
  }

  connect();
}

module.exports = { runBot };
