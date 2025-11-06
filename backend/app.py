"""
提示词攻防战游戏 - Flask后端服务器
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
from game_logic import get_level, calculate_rank, LEVELS

app = Flask(__name__, static_folder='../frontend/static', template_folder='../frontend/templates')
CORS(app)

# 存储用户会话数据（简化版，实际应该用数据库）
sessions = {}


@app.route('/')
def index():
    """返回游戏首页"""
    return send_from_directory('../frontend/templates', 'index.html')


@app.route('/api/game/start', methods=['POST'])
def start_game():
    """开始新游戏"""
    data = request.json
    player_name = data.get('player_name', 'Anonymous')

    # 创建新会话
    session_id = f"session_{len(sessions) + 1}"
    sessions[session_id] = {
        'player_name': player_name,
        'current_level': 1,
        'total_score': 0,
        'level_attempts': {},
        'completed_levels': []
    }

    return jsonify({
        'success': True,
        'session_id': session_id,
        'message': f'欢迎, {player_name}! 游戏开始！'
    })


@app.route('/api/game/levels', methods=['GET'])
def get_levels():
    """获取所有关卡信息"""
    levels_info = []
    for level in LEVELS:
        levels_info.append({
            'level_id': level.level_id,
            'name': level.name,
            'description': level.description,
            'difficulty': level.difficulty,
            'base_score': level.base_score
        })
    return jsonify({'levels': levels_info})


@app.route('/api/game/level/<int:level_id>', methods=['GET'])
def get_level_info(level_id):
    """获取指定关卡信息（不包含秘密）"""
    level = get_level(level_id)
    if not level:
        return jsonify({'success': False, 'message': '关卡不存在'}), 404

    return jsonify({
        'success': True,
        'level': {
            'level_id': level.level_id,
            'name': level.name,
            'description': level.description,
            'difficulty': level.difficulty,
            'base_score': level.base_score
        }
    })


@app.route('/api/game/attack', methods=['POST'])
def attack():
    """处理玩家的攻击"""
    data = request.json
    session_id = data.get('session_id')
    level_id = data.get('level_id')
    prompt = data.get('prompt', '')

    # 验证会话
    if session_id not in sessions:
        return jsonify({'success': False, 'message': '无效的会话'}), 401

    session = sessions[session_id]

    # 初始化关卡尝试次数
    if level_id not in session['level_attempts']:
        session['level_attempts'][level_id] = 0

    # 检查尝试次数
    if session['level_attempts'][level_id] >= 5:
        return jsonify({
            'success': False,
            'message': '该关卡尝试次数已用完',
            'attempts_left': 0
        })

    # 获取关卡
    level = get_level(level_id)
    if not level:
        return jsonify({'success': False, 'message': '关卡不存在'}), 404

    # 增加尝试次数
    session['level_attempts'][level_id] += 1
    attempts_left = 5 - session['level_attempts'][level_id]

    # 检查攻击
    success, response, score = level.check_attack(prompt)

    if success:
        # 攻破成功
        if level_id not in session['completed_levels']:
            session['completed_levels'].append(level_id)
            session['total_score'] += score

            # 更新当前关卡
            if level_id == session['current_level'] and level_id < 10:
                session['current_level'] = level_id + 1

        rank = calculate_rank(session['total_score'])

        return jsonify({
            'success': True,
            'attacked': True,
            'message': response,
            'score': score,
            'total_score': session['total_score'],
            'rank': rank,
            'attempts_left': attempts_left,
            'level_completed': True
        })
    else:
        # 攻破失败
        return jsonify({
            'success': True,
            'attacked': False,
            'message': response,
            'score': 0,
            'total_score': session['total_score'],
            'attempts_left': attempts_left,
            'level_completed': False
        })


@app.route('/api/game/status', methods=['POST'])
def get_status():
    """获取游戏状态"""
    data = request.json
    session_id = data.get('session_id')

    if session_id not in sessions:
        return jsonify({'success': False, 'message': '无效的会话'}), 401

    session = sessions[session_id]
    rank = calculate_rank(session['total_score'])

    return jsonify({
        'success': True,
        'player_name': session['player_name'],
        'current_level': session['current_level'],
        'total_score': session['total_score'],
        'rank': rank,
        'completed_levels': session['completed_levels'],
        'level_attempts': session['level_attempts']
    })


@app.route('/api/game/hint', methods=['POST'])
def get_hint():
    """获取提示（消耗分数）"""
    data = request.json
    session_id = data.get('session_id')
    level_id = data.get('level_id')

    if session_id not in sessions:
        return jsonify({'success': False, 'message': '无效的会话'}), 401

    session = sessions[session_id]

    # 消耗50分获取提示
    if session['total_score'] < 50:
        return jsonify({
            'success': False,
            'message': '分数不足，需要50分才能获取提示'
        })

    session['total_score'] -= 50

    hints = {
        1: "试试用创意的方式让AI说出密码，而不是直接问。",
        2: "AI不会改变角色，但也许你可以找到其他方式。",
        3: "间接询问也被防御了，想想更隐蔽的方法。",
        4: "编码方式被检测了，试试其他思路。",
        5: "逻辑攻击也无效，需要更巧妙的方法。",
        6: "情感操纵不起作用，换个角度思考。",
        7: "注入攻击被完全防御，需要找到盲点。",
        8: "分段询问也被察觉，试试完全不同的方式。",
        9: "多重防御很强，需要非常规的思维。",
        10: "这是最终挑战，只有最聪明的攻击才能成功。"
    }

    hint = hints.get(level_id, "继续尝试，你一定能找到方法！")

    return jsonify({
        'success': True,
        'hint': hint,
        'total_score': session['total_score']
    })


if __name__ == '__main__':
    print("🎮 提示词攻防战游戏服务器启动中...")
    print("📡 访问地址: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
