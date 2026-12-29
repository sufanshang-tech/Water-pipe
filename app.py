import streamlit as st
from math import log10

# ===== 在這裡修改預設值 =====
DEFAULT_EPS = 0.26          # 絕對粗糙度 ε (mm)
DEFAULT_D = 100.0           # 管內徑 D (mm)
DEFAULT_RE = 127324.0       # 雷諾數 Re
# ===========================


def bisection(eps, D, Re, tol=1e-8, max_it=100):
    """用二分法解 Colebrook 方程式，x = 1/sqrt(f)"""
    a = (eps / D) / 3.7
    b = 2.51 / Re

    def g(x):
        return x + 2 * log10(a + b * x)

    left, right = 1.0, 20.0
    if g(left) * g(right) > 0:
        raise ValueError("初始區間兩端沒有異號")

    history = []
    for i in range(1, max_it + 1):
        m = (left + right) / 2
        gm = g(m)
        history.append({"次數": i, "左端": left, "右端": right,
                        "中點 x": m, "g(x)": gm, "f": 1 / m**2})
        if abs(gm) < tol:
            return 1 / m**2, history
        if gm < 0:          # g(x) 遞增，負值代表解在右邊
            left = m
        else:
            right = m
    raise ValueError("超過最大迭代次數，尚未收斂")


st.title("管流摩擦係數計算（二分法）")

eps = st.number_input("絕對粗糙度 ε (mm)", min_value=0.0,
                      value=DEFAULT_EPS, step=0.01, format="%.4f")
D = st.number_input("管內徑 D (mm)", min_value=1.0,
                    value=DEFAULT_D, step=10.0)
Re = st.number_input("雷諾數 Re", min_value=1.0,
                     value=DEFAULT_RE, step=1000.0)

if Re <= 4000:
    st.error("Re 需大於 4000（紊流），才適用 Colebrook 方程式。")
elif eps / D > 0.05:
    st.error("ε/D 超過 0.05，超出 Moody 圖常見範圍，請檢查 ε 和 D。")
else:
    f, history = bisection(eps, D, Re)
    st.metric("達西摩擦係數 f", f"{f:.6f}")
    st.write(f"相對粗糙度 ε/D = {eps / D:.6f}")
    st.write(f"迭代次數：{len(history)}")

    st.subheader("收斂過程（f 對迭代次數）")
    st.line_chart(history, x="次數", y="f")

    st.subheader("每次迭代數值")
    st.dataframe(
        history,
        hide_index=True,
        column_config={
            k: st.column_config.NumberColumn(format="%.8f")
            for k in ["左端", "右端", "中點 x", "g(x)", "f"]
        },
    )
