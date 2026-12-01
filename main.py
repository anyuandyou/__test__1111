import streamlit as st


st.set_page_config(
    page_title="英雄演武場",
    page_icon=":material/swords:",
    layout="wide",
)


class Hero:
    def __init__(self, name: str, hp: int = 100, attack_power: int = 15):
        self.name = name
        self.max_hp = hp
        self.hp = hp
        self.attack_power = attack_power


class Warrior(Hero):
    def __init__(self, name: str, hp: int = 150, attack_power: int = 20, armor: int = 10):
        super().__init__(name, hp, attack_power)
        self.armor = armor


class Mage(Hero):
    def __init__(self, name: str, hp: int = 80, attack_power: int = 10, mp: int = 50):
        super().__init__(name, hp, attack_power)
        self.mp = mp


if "warrior_hp" not in st.session_state:
    st.session_state.warrior_hp = 150
if "mage_hp" not in st.session_state:
    st.session_state.mage_hp = 80
if "mage_mp" not in st.session_state:
    st.session_state.mage_mp = 50
if "battle_log" not in st.session_state:
    st.session_state.battle_log = ["演武場已準備完成，兩位英雄即將交手。"]


def hp_bar(current: int, maximum: int) -> None:
    ratio = max(0, min(1, current / maximum))
    st.progress(ratio, text=f"HP {current} / {maximum}")


def add_log(message: str) -> None:
    st.session_state.battle_log.insert(0, message)
    st.session_state.battle_log = st.session_state.battle_log[:6]


warrior = Warrior("艾爾文")
warrior.hp = st.session_state.warrior_hp
mage = Mage("莉雅")
mage.hp = st.session_state.mage_hp
mage.mp = st.session_state.mage_mp


st.title("英雄演武場", icon=":material/swords:")
st.caption("繼承、戰士與法師，展示你的角色設計與戰鬥技能")

metrics = st.columns(3)
with metrics[0]:
    st.metric("英雄類別", "Hero")
with metrics[1]:
    st.metric("戰士血量", f"{warrior.hp} / {warrior.max_hp}")
with metrics[2]:
    st.metric("法師魔力", f"{mage.mp} / 50")

st.subheader("角色卡", icon=":material/person:")
role_cards = st.columns(2)

with role_cards[0]:
    with st.container(border=True, height="stretch"):
        header = st.container(horizontal=True, vertical_alignment="center")
        with header:
            st.markdown("### 🛡️ 戰士")
            st.badge("近戰", icon=":material/shield:", color="blue")
        st.write("堅韌的前線角色，擅長承受傷害並以盾擊反擊。")
        hp_bar(warrior.hp, warrior.max_hp)
        stats = st.columns(3)
        stats[0].metric("攻擊力", 20)
        stats[1].metric("護甲", 10)
        stats[2].metric("角色", "Warrior")

with role_cards[1]:
    with st.container(border=True, height="stretch"):
        header = st.container(horizontal=True, vertical_alignment="center")
        with header:
            st.markdown("### ✨ 法師")
            st.badge("遠程", icon=":material/auto_fix_high:", color="violet")
        st.write("脆弱但破壞力高，能消耗魔力施放火球術。")
        hp_bar(mage.hp, mage.max_hp)
        stats = st.columns(3)
        stats[0].metric("攻擊力", 10)
        stats[1].metric("魔力", mage.mp)
        stats[2].metric("角色", "Mage")

st.subheader("演武控制台", icon=":material/gamepad:")

arena = st.columns([1.45, 1], gap="medium")
with arena[0]:
    with st.container(border=True):
        st.markdown("#### 戰況")
        battle = st.columns(2)
        battle[0].metric("艾爾文 HP", max(0, warrior.hp))
        battle[1].metric("莉雅 HP", max(0, mage.hp))

        if warrior.hp <= 0 or mage.hp <= 0:
            st.success("本回合已結束！可重置演武場再開一局。")

        action = st.columns(4)
        if action[0].button("盾擊衝撞", icon=":material/shield:", width="stretch"):
            if warrior.hp > 0 and mage.hp > 0:
                mage.hp = max(0, mage.hp - (warrior.attack_power + warrior.armor))
                st.session_state.mage_hp = mage.hp
                add_log(f"艾爾文使出盾擊衝撞，莉雅剩餘 HP：{mage.hp}")
        if action[1].button("火球術", icon=":material/local_fire_department:", width="stretch"):
            if mage.hp > 0 and warrior.hp > 0:
                if mage.mp >= 20:
                    mage.mp -= 20
                    warrior.hp = max(0, warrior.hp - 35)
                    st.session_state.mage_mp = mage.mp
                    st.session_state.warrior_hp = warrior.hp
                    add_log(f"莉雅施放火球術，艾爾文剩餘 HP：{warrior.hp}")
                else:
                    add_log("莉雅魔力不足，無法施放火球術！")
        if action[2].button("回復", icon=":material/healing:", width="stretch"):
            if warrior.hp > 0:
                warrior.hp = min(warrior.max_hp, warrior.hp + 20)
                st.session_state.warrior_hp = warrior.hp
                add_log(f"艾爾文回復了 20 點 HP，目前 HP：{warrior.hp}")
        if action[3].button("重置", icon=":material/restart_alt:", width="stretch"):
            st.session_state.warrior_hp = 150
            st.session_state.mage_hp = 80
            st.session_state.mage_mp = 50
            st.session_state.battle_log = ["演武場已重置，準備下一場戰鬥。"]
            st.rerun()

with arena[1]:
    with st.container(border=True):
        st.markdown("#### 戰鬥紀錄")
        for entry in st.session_state.battle_log:
            st.markdown(f":gray-badge[{entry}]")
