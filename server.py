#!/usr/bin/env python3
"""AI Traffic Command Center - classroom simulation API (no live cameras or hardware)."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse
from collections import deque
import json, time, math, random, threading, csv, io, os

ROOT = Path(__file__).resolve().parent
random.seed(42)
LOCK = threading.RLock()
START = time.time()
SCENARIOS = {'normal': 1.0, 'rush': 1.75, 'incident': 1.32, 'clear': 0.48}
state = {'scenario': 'normal', 'running': True, 'emergency_until': 0.0, 'emergency_route': 'North', 'tick': 0, 'last_tick': time.time(), 'history': deque(maxlen=120), 'events': deque(maxlen=50), 'counts': {}, 'phase': 'North–South', 'remaining': 35, 'green_duration': 35, 'pause_started': None}

def event(message, level='info'):
    state['events'].appendleft({'time': time.strftime('%H:%M:%S'), 'message': message, 'level': level})

def snapshot():
    with LOCK:
        now = time.time()
        effective_now = state.get('pause_started') if not state['running'] and state.get('pause_started') else now
        emergency = effective_now < state['emergency_until']
        return {'mode': 'SIMULATION', 'scenario': state['scenario'], 'running': state['running'], 'emergency': emergency,
                'emergency_route': state['emergency_route'] if emergency else None,
                'emergency_seconds': max(0, math.ceil(state['emergency_until'] - effective_now)) if emergency else 0,
                'phase': state['phase'], 'remaining': state['remaining'], 'green_duration': state['green_duration'],
                'counts': dict(state['counts']), 'total': sum(state['counts'].values()),
                'risk': risk_score(state['counts'], state['scenario']), 'history': list(state['history']),
                'events': list(state['events'])[:12], 'uptime': int(now - START), 'timestamp': int(now * 1000)}

def risk_score(counts, scenario):
    load = sum(counts.values())
    return min(99, max(4, round(9 + load * .53 + (17 if scenario == 'incident' else 0))))

def simulate_tick():
    with LOCK:
        if not state['running']:
            return
        state['tick'] += 1
        t = state['tick']
        factor = SCENARIOS[state['scenario']]
        distribution = {'North': 20, 'East': 14, 'South': 17, 'West': 11}
        counts = {}
        for i, (direction, base) in enumerate(distribution.items()):
            wave = math.sin(t / 6 + i * 1.8) * 4
            counts[direction] = max(0, round((base + wave + random.randint(-3, 3)) * factor))
        state['counts'] = counts
        total = sum(counts.values())
        adaptive = max(18, min(75, round(20 + total * .3)))
        active = time.time() < state['emergency_until']
        if active:
            state['phase'] = state['emergency_route'] + ' priority'
            state['remaining'] = max(0, math.ceil(state['emergency_until'] - time.time()))
            state['green_duration'] = 60
        else:
            if state['phase'].endswith(' priority'):
                state['phase'] = 'North–South'
                state['remaining'] = adaptive
                event('Emergency priority completed; adaptive schedule restored', 'success')
            state['green_duration'] = adaptive
            state['remaining'] -= 1
            if state['remaining'] <= 0:
                state['phase'] = 'East–West' if state['phase'] == 'North–South' else 'North–South'
                state['remaining'] = adaptive
                event('Signal phase switched to ' + state['phase'], 'info')
        state['history'].append({'time': time.strftime('%H:%M:%S'), 'total': total, 'risk': risk_score(counts, state['scenario']), 'green': adaptive})

def run_loop():
    while True:
        simulate_tick()
        time.sleep(1)

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)
    def log_message(self, fmt, *args):
        pass
    def reply(self, status, data):
        payload = json.dumps(data).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)
    def do_GET(self):
        path = urlparse(self.path).path
        if path == '/api/state': return self.reply(200, snapshot())
        if path == '/api/health': return self.reply(200, {'ok': True, 'mode': 'SIMULATION', 'service': 'traffic-command-center'})
        if path == '/api/export':
            with LOCK: history = list(state['history'])
            output = io.StringIO()
            writer = csv.DictWriter(output, fieldnames=['time', 'total', 'risk', 'green'])
            writer.writeheader(); writer.writerows(history)
            body = output.getvalue().encode()
            self.send_response(200)
            self.send_header('Content-Type', 'text/csv')
            self.send_header('Content-Disposition', 'attachment; filename="traffic_simulation_history.csv"')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers(); self.wfile.write(body)
            return
        if path == '/': self.path = '/index.html'
        return super().do_GET()
    def do_POST(self):
        path = urlparse(self.path).path
        if path != '/api/control': return self.reply(404, {'error': 'Unknown endpoint'})
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if size < 1 or size > 4096: return self.reply(413, {'error': 'Payload too large'})
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict): return self.reply(400, {'error': 'Expected JSON object'})
            action = data.get('action')
            with LOCK:
                if action == 'scenario':
                    name = data.get('scenario')
                    if name not in SCENARIOS: return self.reply(400, {'error': 'Invalid scenario'})
                    state['scenario'] = name
                    event('Scenario changed to ' + name.title(), 'info')
                elif action == 'pause':
                    state['running'] = False
                    state['pause_started'] = time.time()
                    event('Simulation paused', 'warning')
                elif action == 'resume':
                    if not state['running'] and state.get('pause_started') and state['emergency_until'] > state['pause_started']:
                        state['emergency_until'] += time.time() - state['pause_started']
                    state['pause_started'] = None
                    state['running'] = True
                    event('Simulation resumed', 'success')
                elif action == 'emergency':
                    route = data.get('route', 'North')
                    if route not in ('North', 'South', 'East', 'West'): return self.reply(400, {'error': 'Invalid emergency route'})
                    state['emergency_route'] = route
                    state['emergency_until'] = time.time() + 30
                    state['phase'] = route + ' priority'
                    state['remaining'] = 30
                    state['green_duration'] = 60
                    event('SIMULATED emergency priority activated: ' + route, 'warning')
                elif action == 'clear_emergency':
                    state['emergency_until'] = 0
                    state['phase'] = 'North–South'
                    state['remaining'] = 25
                    event('Emergency priority cleared', 'success')
                elif action == 'reset':
                    state['scenario'] = 'normal'; state['running'] = True
                    state['emergency_until'] = 0
                    state['tick'] = 0; state['pause_started'] = None; state['phase'] = 'North–South'; state['remaining'] = 35; state['green_duration'] = 35
                    state['history'].clear(); state['events'].clear()
                    event('Simulation reset', 'info')
                    simulate_tick()
                else: return self.reply(400, {'error': 'Invalid action'})
            return self.reply(200, snapshot())
        except (ValueError, UnicodeError, json.JSONDecodeError):
            return self.reply(400, {'error': 'Invalid JSON'})

if __name__ == '__main__':
    with LOCK:
        event('Demo backend initialized; no live CCTV connected', 'info')
        simulate_tick()
    threading.Thread(target=run_loop, daemon=True).start()
    port = int(os.environ.get('PORT', '8000'))
    print(f'Open http://localhost:{port} (Ctrl+C to stop)')
    ThreadingHTTPServer(('127.0.0.1', port), Handler).serve_forever()
