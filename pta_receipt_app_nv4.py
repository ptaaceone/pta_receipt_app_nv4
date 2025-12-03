
import streamlit as st
import pandas as pd
import itertools

st.set_page_config(page_title="PTA レシート仕分け v4+49 Web対応", layout="wide")
st.title("PTA レシート自動仕分け v4改良版（+49まで）")

# ------------------------------
# 初期化
# ------------------------------
if "sets" not in st.session_state:
    st.session_state.sets = []
if "sort_desc" not in st.session_state:
    st.session_state.sort_desc = {}
if "total_numbers" not in st.session_state:
    st.session_state.total_numbers = 0
if "total_amount" not in st.session_state:
    st.session_state.total_amount = 0

# ------------------------------
# レシート入力
# ------------------------------
st.subheader("レシート金額をスペース区切りで入力")
input_text = st.text_area("例：3240 1280 5400 980 …", height=120)

# ------------------------------
# 目標金額
# ------------------------------
target = st.number_input("1セットの目標金額", min_value=1, value=54000)
MAX_OVER = target + 59# ここを+59に設定

# ------------------------------
# パース処理
# ------------------------------
def parse_numbers(text):
    try:
        return [int(x) for x in text.replace("、"," ").replace(","," ").split() if x.strip().isdigit()]
    except:
        return []

numbers = parse_numbers(input_text)
current_total = sum(numbers)
approx_sets = current_total // target if target else 0
st.info(f"🧾 入力合計: {current_total:,}円   📦 おおよそ作れるセット数: {approx_sets}セット")

# ------------------------------
# セット計算ロジック
# ------------------------------
def find_set(remaining, target, max_over):
    # ピッタリ狙い
    for r in range(1, min(4, len(remaining)+1)):
        for comb in itertools.combinations(remaining, r):
            if sum(comb) == target:
                return list(comb), target
    # 貪欲法：大きい順に詰める
    current = []
    total = 0
    for x in sorted(remaining, reverse=True):
        if total + x <= max_over:
            current.append(x)
            total += x
    if not current:
        current = [remaining[0]]
        total = remaining[0]
    return current, total

# ------------------------------
# 計算
# ------------------------------
if st.button("計算する"):
    if not numbers:
        st.warning("レシートを入力してください")
    else:
        remaining = numbers.copy()
        new_sets = []
        while remaining:
            s, total_s = find_set(remaining, target, MAX_OVER)
            for x in s:
                remaining.remove(x)
            new_sets.append((s, total_s))
        st.session_state.total_numbers += sum(len(s[0]) for s in new_sets)
        st.session_state.total_amount += sum(s[1] for s in new_sets)
        st.session_state.sets.extend(new_sets)

# ------------------------------
# 計算済セット表示
# ------------------------------
summary_text = ""
if st.session_state.sets:
    st.subheader("計算済セット")
    for i, (comb, total) in enumerate(st.session_state.sets):
        desc = st.session_state.sort_desc.get(i, True)
        comb_sorted = sorted(comb, reverse=desc)
        diff = total - target
        diff_text = f"（{'+' if diff>0 else ''}{diff:,}円）" if diff != 0 else ""
        def delete_set(idx=i):
            st.session_state.sets.pop(idx)
        with st.expander(f"セット {i+1} / {len(comb)}枚 / {total:,}円 {diff_text}"):
            df_display = pd.DataFrame({"レシート": comb_sorted})
            # 重複や10万超えを強調
            def highlight_val(val):
                if val > 100000:
                    return 'color: red; font-weight: bold;'
                if comb_sorted.count(val) > 1:
                    return 'background-color: yellow; font-weight: bold;'
                return ''
            st.table(df_display.style.applymap(highlight_val))
            col1, col2 = st.columns(2)
            with col1:
                label = "降順" if desc else "昇順"
                if st.button(f"並び替え {i}（{label}）"):
                    st.session_state.sort_desc[i] = not desc
            with col2:
                st.button(f"削除 {i}", on_click=delete_set)
        summary_text += f"セット{i+1} ({len(comb)}枚) 合計 {total:,}円 {diff_text}\n{comb_sorted}\n\n"

    st.subheader("まとめてコピー")
    st.text_area("コピー用", summary_text, height=200)

# ------------------------------
# 総集計
# ------------------------------
st.success(f"📦 総枚数: {st.session_state.total_numbers}枚   💰 総合計: {st.session_state.total_amount:,}円")

# ------------------------------
# 初期化
# ------------------------------
if st.button("全リセット"):
    st.session_state.sets = []
    st.session_state.sort_desc = {}
    st.session_state.total_numbers = 0
    st.session_state.total_amount = 0
