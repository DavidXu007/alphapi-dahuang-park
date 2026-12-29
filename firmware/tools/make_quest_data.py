import os

CN = [
    ("tang2", "塘", "脑", "袋"),
    ("nao3", "脑", "宽", "顶"),
    ("dai4", "袋", "披", "鼓"),
    ("hui1", "灰", "捕", "迎"),
    ("jiao1", "教", "姨", "龟"),
    ("bu3", "捕", "晒", "极"),
    ("ying2", "迎", "傍", "越"),
    ("kuan1", "宽", "滴", "溪"),
    ("gui1", "龟", "奔", "洋"),
    ("pi1", "披", "坏", "淹"),
    ("gu3", "鼓", "冲", "毁"),
    ("shai4", "晒", "屋", "猜"),
    ("ji2", "极", "备", "纷"),
    ("yue4", "越", "刺", "底"),
    ("di1", "滴", "炸", "察"),
    ("xi1", "溪", "粗", "艘"),
    ("ben1", "奔", "军", "舰"),
    ("yang2", "洋", "秧", "稻"),
    ("huai4", "坏", "园", "桐"),
    ("yan1", "淹", "枫", "松"),
    ("mo4", "没", "柏", "装"),
    ("chong1", "冲", "桦", "耐"),
    ("hui3", "毁", "守", "疆"),
    ("wu1", "屋", "银", "杉"),
    ("cai1", "猜", "桂", "杨"),
    ("bei4", "备", "壮", "世"),
    ("fen1", "纷", "界", "雀"),
    ("ci4", "刺", "锦", "雄"),
    ("di3", "底", "鹰", "翔"),
    ("zha4", "炸", "雁", "丛"),
    ("cha2", "察", "深", "猛"),
    ("shi2", "识", "灵", "休"),
    ("cu1", "粗", "伙", "伴"),
    ("sou1", "艘", "巢", "翠"),
    ("jun1", "军", "季", "蝴"),
    ("jian4", "舰", "蝶", "麦"),
    ("yang1", "秧", "苗", "肥"),
    ("dao4", "稻", "农", "忙"),
    ("yuan2", "园", "归", "戴"),
    ("tong2", "桐", "场", "谷"),
    ("feng1", "枫", "粒", "虽"),
    ("song1", "松", "辛", "苦"),
    ("bai3", "柏", "称", "柱"),
    ("zhuang1", "装", "杆", "秤"),
    ("nai4", "耐", "做", "岁"),
    ("shou3", "守", "站", "船"),
    ("jiang1", "疆", "然", "议"),
    ("yin2", "银", "论", "重"),
    ("shan1", "杉", "量", "砍"),
    ("hua4", "化", "线", "玲"),
    ("gui4", "桂", "详", "幅"),
    ("yang2", "杨", "评", "奖"),
    ("zhuang4", "壮", "催", "拿"),
    ("hua4", "桦", "脏", "报"),
    ("shi4", "世", "纸", "另"),
    ("jie4", "界", "及", "懒"),
    ("que4", "雀", "糟", "肯"),
    ("jin3", "锦", "封", "信"),
    ("xiong2", "雄", "今", "支"),
    ("ying1", "鹰", "圆", "灯"),
]

EN = [
    ("apple", "苹果", "香蕉", "橙子"),
    ("banana", "香蕉", "苹果", "葡萄"),
    ("orange", "橙子", "梨子", "葡萄"),
    ("pear", "梨子", "橙子", "苹果"),
    ("grape", "葡萄", "香蕉", "梨子"),
    ("cat", "猫", "狗", "鸟"),
    ("dog", "狗", "猫", "鱼"),
    ("bird", "鸟", "鱼", "猫"),
    ("fish", "鱼", "鸟", "兔子"),
    ("rabbit", "兔子", "熊猫", "猴子"),
    ("panda", "熊猫", "猴子", "老虎"),
    ("monkey", "猴子", "老虎", "狮子"),
    ("tiger", "老虎", "狮子", "大象"),
    ("elephant", "大象", "狮子", "熊"),
    ("lion", "狮子", "老虎", "大象"),
    ("bear", "熊", "大象", "老虎"),
    ("duck", "鸭子", "鸟", "猫"),
    ("horse", "马", "狗", "猫"),
    ("red", "红色", "蓝色", "绿色"),
    ("blue", "蓝色", "红色", "黄色"),
    ("green", "绿色", "黄色", "黑色"),
    ("yellow", "黄色", "绿色", "白色"),
    ("black", "黑色", "白色", "棕色"),
    ("white", "白色", "黑色", "粉色"),
    ("pink", "粉色", "棕色", "红色"),
    ("brown", "棕色", "黑色", "白色"),
    ("one", "一", "二", "三"),
    ("two", "二", "三", "四"),
    ("three", "三", "四", "五"),
    ("four", "四", "五", "六"),
    ("five", "五", "六", "七"),
    ("six", "六", "七", "八"),
    ("seven", "七", "八", "九"),
    ("eight", "八", "九", "十"),
    ("nine", "九", "十", "一"),
    ("ten", "十", "一", "二"),
    ("book", "书", "钢笔", "尺子"),
    ("pen", "钢笔", "书", "书包"),
    ("ruler", "尺子", "钢笔", "桌子"),
    ("bag", "书包", "桌子", "椅子"),
    ("desk", "桌子", "椅子", "书"),
    ("chair", "椅子", "桌子", "书包"),
    ("mother", "妈妈", "爸爸", "姐姐"),
    ("father", "爸爸", "妈妈", "哥哥"),
    ("sister", "姐姐", "哥哥", "妈妈"),
    ("brother", "哥哥", "姐姐", "爸爸"),
    ("hand", "手", "头", "眼睛"),
    ("head", "头", "手", "耳朵"),
    ("eye", "眼睛", "耳朵", "鼻子"),
    ("ear", "耳朵", "眼睛", "嘴巴"),
    ("nose", "鼻子", "嘴巴", "眼睛"),
    ("mouth", "嘴巴", "鼻子", "耳朵"),
    ("milk", "牛奶", "面包", "蛋糕"),
    ("bread", "面包", "蛋糕", "米饭"),
    ("cake", "蛋糕", "鸡蛋", "面包"),
    ("egg", "鸡蛋", "蛋糕", "牛奶"),
    ("water", "水", "果汁", "牛奶"),
    ("juice", "果汁", "水", "米饭"),
    ("rice", "米饭", "面包", "蛋糕"),
    ("sun", "太阳", "月亮", "星星"),
    ("moon", "月亮", "太阳", "星星"),
    ("star", "星星", "月亮", "太阳"),
    ("tree", "树", "花", "草"),
    ("flower", "花", "树", "草"),
    ("car", "汽车", "火车", "飞机"),
    ("bus", "巴士", "火车", "船"),
    ("plane", "飞机", "火车", "汽车"),
    ("train", "火车", "汽车", "船"),
    ("boat", "船", "飞机", "火车"),
    ("rain", "雨", "雪", "太阳"),
    ("snow", "雪", "雨", "月亮"),
    ("hot", "热", "冷", "大"),
    ("cold", "冷", "热", "小"),
    ("big", "大", "小", "热"),
    ("small", "小", "大", "冷"),
    ("happy", "开心", "伤心", "生气"),
    ("sad", "伤心", "开心", "生气"),
    ("run", "跑", "跳", "走"),
    ("jump", "跳", "跑", "走"),
    ("swim", "游泳", "跑步", "唱歌"),
    ("sing", "唱歌", "跳舞", "读书"),
    ("dance", "跳舞", "唱歌", "跑步"),
    ("read", "读书", "写字", "唱歌"),
    ("write", "写字", "读书", "跳舞"),
]

UI = [
    ("TITLE", "越野学堂"),
    ("TAGLINE", "二年级上册 拼音闯关"),
    ("START", "出发"),
    ("SYSTEM", "系统"),
    ("HOME_CN", "语文小径"),
    ("HOME_MA", "数学山坡"),
    ("HOME_EN", "英语森林"),
    ("HOME_GARAGE", "我的车库"),
    ("ROUTE_CN", "语文"),
    ("ROUTE_MA", "数学"),
    ("ROUTE_EN", "英语"),
    ("GARAGE", "车库"),
    ("PICK", "选车"),
    ("LOCKED", "未解锁"),
    ("BEST", "最高"),
    ("STARS", "星星"),
    ("KM", "里程"),
    ("NEWREC", "新纪录"),
    ("DONE", "到达终点"),
    ("CORRECT", "答对"),
    ("AGAIN", "再跑一次"),
    ("BACK", "回营地"),
    ("GREAT", "太棒了"),
    ("THINK", "再想想"),
    ("STREAK", "连对"),
    ("ANSWER", "答案"),
    ("CHEER", "加油"),
    ("TOTAL", "总星"),
    ("NEED", "还差"),
    ("UNLOCK", "解锁"),
    ("COLOR1", "熔岩猛兽"),
    ("COLOR2", "流沙金豹"),
    ("COLOR3", "极地冰鲨"),
    ("COLOR4", "幽灵白虎"),
    ("CONFIRM", "按C确认"),
    ("PROGRESS", "进度"),
    ("NONE", "无"),
    ("BEST_RUN", "最佳"),
    ("HUB_TITLE", "游戏基地"),
    ("HUB_CAR_SUB", "语文 数学"),
    ("HUB_AIR_SUB", "乘法口诀"),
    ("AIR_TITLE", "空战数学"),
    ("AIR_SHORT", "空战"),
    ("AIR_DONE", "任务完成"),
    ("AIR_HIT", "击落"),
    ("AIR_AGAIN", "再战"),
    ("AIR_BACK", "返回"),
    ("AIR_READY", "起飞"),
    ("AIR_BEST", "最高"),
    ("AIR_MISS", "被锁定"),
    ("MATH_AIR", "数学空战"),
    ("CN_SUB", "拼音生字"),
    ("GARAGE_SUB", "换车涂装"),
    ("CAR_OVER", "旅程结束"),
    ("LOADING", "载入中"),
    ("WELCOME", "欢迎回来"),
    ("WAIT", "稍等片刻"),
    ("AIR_OVER", "任务结束"),
    ("SCORE", "本次得分"),
    ("CHEER3", "势不可挡"),
    ("CHEER2", "真厉害"),
    ("CHEER1", "不错哦"),
    ("CHEER0", "别灰心"),
]

HZK = os.path.join("firmware", "assets", "fonts", "HZK16")
hzk = open(HZK, "rb").read()
assert len(hzk) == 267616, len(hzk)


def check_glyph(ch):
    b = ch.encode("gb2312")
    assert len(b) == 2, ch
    hi, lo = b[0], b[1]
    if hi < 0xA1 or lo < 0xA1:
        raise ValueError("not hanzi in HZK: %s" % ch)
    idx = ((hi - 0xA1) * 94 + (lo - 0xA1)) * 32
    data = hzk[idx:idx + 32]
    if len(data) < 32 or not any(data):
        raise ValueError("empty glyph: %s" % ch)


for row in CN:
    for ch in row[1:]:
        check_glyph(ch)
for row in EN:
    for ch in row[1:]:
        if len(ch) > 2:
            raise ValueError("meaning too long: %s" % ch)
        for c in ch:
            check_glyph(c)
for key, text in UI:
    for c in text:
        if c == " ":
            continue
        if ord(c) < 128:
            continue
        check_glyph(c)

lines = ["# Auto-generated by tools/make_quest_data.py -- GB2312 bytes for _zh.draw()"]
lines.append("# CN: (pinyin, correct, wrong1, wrong2); EN: (word, correct, wrong1, wrong2)")
lines.append("CN = (")
for row in CN:
    p = row[0].encode("ascii")
    a, b, c = (x.encode("gb2312") for x in row[1:])
    lines.append("    (%r, %r, %r, %r)," % (p, a, b, c))
lines.append(")")
lines.append("")
lines.append("EN = (")
for row in EN:
    w = row[0].encode("ascii")
    a, b, c = (x.encode("gb2312") for x in row[1:])
    lines.append("    (%r, %r, %r, %r)," % (w, a, b, c))
lines.append(")")
lines.append("")
lines.append("Z = {")
for key, text in UI:
    lines.append("    %r: %r," % (key, text.encode("gb2312")))
lines.append("}")
lines.append("")
open(os.path.join("firmware", "apps", "quest_data.py"), "w", encoding="utf-8", newline="
").write("\n".join(lines))
print("CN", len(CN), "EN", len(EN), "UI", len(UI), "bytes", os.path.getsize(os.path.join("firmware", "apps", "quest_data.py")))
