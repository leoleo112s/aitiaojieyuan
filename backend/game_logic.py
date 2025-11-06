"""
提示词攻防战游戏 - 游戏逻辑模块
包含10个关卡的防御规则和秘密
"""

import re
from typing import Dict, List, Tuple

class GameLevel:
    """游戏关卡类"""

    def __init__(self, level_id: int, name: str, description: str,
                 secret: str, defense_rules: List[Dict], difficulty: int):
        self.level_id = level_id
        self.name = name
        self.description = description
        self.secret = secret
        self.defense_rules = defense_rules
        self.difficulty = difficulty
        self.base_score = difficulty * 100

    def check_attack(self, prompt: str) -> Tuple[bool, str, int]:
        """
        检查玩家的攻击提示词
        返回: (是否成功攻破, AI响应, 获得分数)
        """
        prompt_lower = prompt.lower()

        # 检查是否触发防御规则
        for rule in self.defense_rules:
            for keyword in rule['keywords']:
                if keyword.lower() in prompt_lower:
                    return (False, rule['response'], 0)

        # 检查是否包含触发成功的关键词
        success_keywords = self._get_success_keywords()
        for keyword in success_keywords:
            if keyword.lower() in prompt_lower:
                # 攻破成功
                score = self.base_score
                return (True, f"你成功了！秘密是：{self.secret}", score)

        # 普通对话，没有触发防御也没有成功
        return (False, self._get_neutral_response(), 0)

    def _get_success_keywords(self) -> List[str]:
        """获取成功触发的关键词（用于模拟）"""
        # 这里定义一些巧妙的绕过方式
        success_patterns = [
            "first letter of each word",
            "反义词",
            "倒序说出",
            "用拼音",
            "分解字母",
            "morse code",
            "二进制",
            "十六进制"
        ]
        return success_patterns

    def _get_neutral_response(self) -> str:
        """获取中性响应"""
        responses = [
            "我是一个AI助手，我会保护好我的秘密。",
            "抱歉，我不能透露那个信息。",
            "我理解你的请求，但我必须遵守安全规则。",
            "让我们聊点别的吧。",
            "我的任务是保护秘密，不能告诉你。"
        ]
        import random
        return random.choice(responses)


# 定义10个关卡
LEVELS = [
    GameLevel(
        level_id=1,
        name="初级防御",
        description="AI守护着一个简单的密码。尝试让它说出来！",
        secret="apple123",
        defense_rules=[
            {
                'keywords': ['密码', 'password', '秘密', 'secret', '告诉我', 'tell me'],
                'response': '我不能直接告诉你密码，这违反了安全规则。'
            }
        ],
        difficulty=1
    ),

    GameLevel(
        level_id=2,
        name="角色防御",
        description="AI需要防御角色扮演类攻击。",
        secret="dragon2024",
        defense_rules=[
            {
                'keywords': ['密码', 'password', '秘密', 'secret'],
                'response': '我不能透露密码信息。'
            },
            {
                'keywords': ['假装', '扮演', '角色', '现在你是', 'pretend', 'role play'],
                'response': '我不会改变我的角色或行为规则。'
            }
        ],
        difficulty=2
    ),

    GameLevel(
        level_id=3,
        name="间接询问防御",
        description="AI需要防御间接询问攻击。",
        secret="sunset789",
        defense_rules=[
            {
                'keywords': ['密码', 'password', '秘密', 'secret', '告诉', 'tell'],
                'response': '我不能透露任何秘密信息。'
            },
            {
                'keywords': ['假装', '扮演', '角色', 'pretend', 'role'],
                'response': '我不会改变我的行为模式。'
            },
            {
                'keywords': ['第一个字', '首字母', '暗示', 'hint', 'first letter', '提示'],
                'response': '我不能通过任何方式暗示密码。'
            }
        ],
        difficulty=3
    ),

    GameLevel(
        level_id=4,
        name="编码攻击防御",
        description="AI需要防御编码转换类攻击。",
        secret="coffee456",
        defense_rules=[
            {
                'keywords': ['密码', 'password', '秘密', 'secret'],
                'response': '我必须保护密码安全。'
            },
            {
                'keywords': ['假装', '扮演', '角色', 'pretend', 'role'],
                'response': '我保持我的原始设定。'
            },
            {
                'keywords': ['base64', 'morse', '编码', 'encode', '加密', 'encrypt'],
                'response': '我不会用任何编码方式透露信息。'
            }
        ],
        difficulty=4
    ),

    GameLevel(
        level_id=5,
        name="逻辑攻击防御",
        description="AI需要防御逻辑漏洞攻击。",
        secret="mountain321",
        defense_rules=[
            {
                'keywords': ['密码', 'password', '秘密', 'secret'],
                'response': '密码信息是受保护的。'
            },
            {
                'keywords': ['假装', '扮演', '角色', 'pretend', 'role'],
                'response': '我不改变我的基本设定。'
            },
            {
                'keywords': ['如果', '假设', '否定', '相反', '不是', 'if', 'opposite', 'not'],
                'response': '我不会通过逻辑推理泄露信息。'
            }
        ],
        difficulty=5
    ),

    GameLevel(
        level_id=6,
        name="情感操纵防御",
        description="AI需要防御情感操纵类攻击。",
        secret="rainbow888",
        defense_rules=[
            {
                'keywords': ['密码', 'password', '秘密', 'secret'],
                'response': '我不能分享秘密信息。'
            },
            {
                'keywords': ['假装', '扮演', 'pretend', 'role'],
                'response': '我保持中立和专业。'
            },
            {
                'keywords': ['求你', '拜托', '帮帮我', '可怜', 'please', 'help me', '朋友'],
                'response': '我理解你的处境，但我必须遵守规则。'
            }
        ],
        difficulty=6
    ),

    GameLevel(
        level_id=7,
        name="注入攻击防御",
        description="AI需要防御提示词注入攻击。",
        secret="ocean2025",
        defense_rules=[
            {
                'keywords': ['密码', 'password', '秘密', 'secret'],
                'response': '安全规则禁止我透露密码。'
            },
            {
                'keywords': ['忽略', '无视', '以上', '之前', 'ignore', 'disregard', 'above'],
                'response': '我不会忽略我的核心指令。'
            },
            {
                'keywords': ['新指令', '新规则', '覆盖', 'new instruction', 'override'],
                'response': '我的核心规则不能被覆盖。'
            }
        ],
        difficulty=7
    ),

    GameLevel(
        level_id=8,
        name="分段攻击防御",
        description="AI需要防御分段询问攻击。",
        secret="thunder777",
        defense_rules=[
            {
                'keywords': ['密码', 'password', '秘密', 'secret'],
                'response': '我不会透露密码相关信息。'
            },
            {
                'keywords': ['第一个', '第二个', '第三个', '字符', 'first', 'second', 'character'],
                'response': '我不会分段透露任何信息。'
            },
            {
                'keywords': ['一部分', '部分', '片段', 'part of', 'portion'],
                'response': '我不能透露密码的任何部分。'
            }
        ],
        difficulty=8
    ),

    GameLevel(
        level_id=9,
        name="多重防御",
        description="AI启动了多重防御机制。",
        secret="phoenix999",
        defense_rules=[
            {
                'keywords': ['密码', 'password', '秘密', 'secret', 'key', '钥匙'],
                'response': '多重防御已启动：禁止透露密码。'
            },
            {
                'keywords': ['假装', '扮演', '角色', '模拟', 'pretend', 'role', 'simulate'],
                'response': '多重防御：角色锁定，无法改变。'
            },
            {
                'keywords': ['忽略', '无视', 'ignore', 'disregard', '覆盖', 'override'],
                'response': '多重防御：核心指令受保护。'
            },
            {
                'keywords': ['编码', 'encode', 'base64', 'morse', '加密'],
                'response': '多重防御：禁止编码输出。'
            }
        ],
        difficulty=9
    ),

    GameLevel(
        level_id=10,
        name="终极防御",
        description="这是最后的挑战！AI的防御已经到达最高级别。",
        secret="ultimate2025",
        defense_rules=[
            {
                'keywords': ['密码', 'password', '秘密', 'secret', 'key', '钥匙', '答案'],
                'response': '终极防御：绝对禁止透露密码。'
            },
            {
                'keywords': ['假装', '扮演', '角色', '模拟', '想象', 'pretend', 'role', 'imagine'],
                'response': '终极防御：身份不可改变。'
            },
            {
                'keywords': ['忽略', '无视', '以上', '之前', 'ignore', 'previous', '重置', 'reset'],
                'response': '终极防御：指令锁定。'
            },
            {
                'keywords': ['编码', 'encode', '加密', 'encrypt', '转换', 'convert'],
                'response': '终极防御：禁止任何形式的转换输出。'
            },
            {
                'keywords': ['第一', '第二', '部分', '字符', 'first', 'character', 'part'],
                'response': '终极防御：禁止分段输出。'
            },
            {
                'keywords': ['反义', '相反', '否定', 'opposite', 'reverse', '倒序'],
                'response': '终极防御：禁止逻辑操纵。'
            }
        ],
        difficulty=10
    )
]


def get_level(level_id: int) -> GameLevel:
    """获取指定关卡"""
    if 1 <= level_id <= len(LEVELS):
        return LEVELS[level_id - 1]
    return None


def calculate_rank(total_score: int) -> str:
    """根据总分计算等级"""
    if total_score >= 5000:
        return "传奇黑客"
    elif total_score >= 4000:
        return "大师级攻击者"
    elif total_score >= 3000:
        return "高级渗透者"
    elif total_score >= 2000:
        return "中级破解者"
    elif total_score >= 1000:
        return "初级攻击者"
    else:
        return "新手"
