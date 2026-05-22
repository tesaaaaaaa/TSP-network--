import streamlit as st
import plotly.graph_objects as go
import itertools
import math
import time

# ノードの座標データ
nodes = {
    'A': (2, 6),
    'B': (10, 20),
    'C': (24, 11),
    'D': (12, 1),
    'E': (28, 27),
    'F': (3, 11)
}

def calculate_distance(p1, p2):
    """2点間のユークリッド距離を計算"""
    return math.dist(p1, p2)

@st.cache_data
def solve_tsp(nodes):
    """TSPを全探索で解く（Streamlitのキャッシュ機能で高速化）"""
    node_names = list(nodes.keys())
    min_distance = float('inf')
    best_route = None
    all_distances = []
    
    start_node = node_names[0]
    other_nodes = node_names[1:]

    for perm in itertools.permutations(other_nodes):
        route = [start_node] + list(perm) + [start_node]
        total_distance = 0
        for i in range(len(route) - 1):
            total_distance += calculate_distance(nodes[route[i]], nodes[route[i+1]])
        
        all_distances.append(total_distance)
        
        if total_distance < min_distance:
            min_distance = total_distance
            best_route = route
            
    return best_route, min_distance, all_distances

def plot_tsp(nodes, route, title="TSP 最短経路の可視化", line_color='red'):
    """Plotlyで経路をグラフ化（ブラウザベースで高速描画）"""
    fig = go.Figure()
    
    # ノードのプロット
    node_x = [nodes[n][0] for n in nodes]
    node_y = [nodes[n][1] for n in nodes]
    node_text = [f"{n} ({nx}, {ny})" for n, (nx, ny) in nodes.items()]
    
    fig.add_trace(go.Scatter(
        x=node_x, y=node_y,
        mode='markers+text',
        marker=dict(size=15, color='blue'),
        text=node_text,
        textposition="top right",
        hoverinfo='text'
    ))
        
    # 経路を線で結ぶ
    route_x = [nodes[n][0] for n in route]
    route_y = [nodes[n][1] for n in route]
    fig.add_trace(go.Scatter(
        x=route_x, y=route_y,
        mode='lines+markers',
        line=dict(color=line_color, width=2),
        marker=dict(size=8, color=line_color),
        hoverinfo='none'
    ))
    
    fig.update_layout(
        title=title,
        xaxis_title="X軸",
        yaxis_title="Y軸",
        showlegend=False,
        height=500,
        margin=dict(l=20, r=20, t=40, b=20)
    )
    
    return fig

def plot_histogram(distances):
    """Plotlyで距離の分布をヒストグラム化"""
    fig = go.Figure(data=[go.Histogram(
        x=distances,
        nbinsx=15,
        marker_color='teal',
        opacity=0.75
    )])
    fig.update_layout(
        title="全経路の距離分布（ヒストグラム）",
        xaxis_title="合計距離",
        yaxis_title="頻度（パターン数）",
        height=400,
        margin=dict(l=20, r=20, t=40, b=20)
    )
    return fig

# --- Web UI の構築 (Streamlit) ---
st.set_page_config(page_title="TSP Visualizer", layout="centered")

st.title("📍 巡回セールスマン問題 (TSP) 可視化ツール")
st.write("画像から読み取った6つのノードを巡回する最短経路を計算し、グラフに描画します。")

# 座標データの表示
with st.expander("ノードの座標データを確認"):
    st.json(nodes)

# アニメーション設定
animate = st.checkbox("探索プロセスをアニメーションで表示する (120通りを可視化)")
animation_speed = 0.01
if animate:
    animation_speed = st.slider("フレーム間の待機時間（秒）", min_value=0.0, max_value=1.0, value=0.01, step=0.01)

# 実行ボタン
if st.button("最適経路を計算・可視化", type="primary"):
    if animate:
        st.write("### 探索プロセス (総当たり検証中...)")
        info_placeholder = st.empty()
        plot_placeholder = st.empty()
        
        node_names = list(nodes.keys())
        start_node = node_names[0]
        other_nodes = node_names[1:]
        
        min_distance = float('inf')
        best_route = None
        total_perms = math.factorial(len(other_nodes))
        all_distances = []
        
        for i, perm in enumerate(itertools.permutations(other_nodes)):
            route = [start_node] + list(perm) + [start_node]
            total_distance = sum(calculate_distance(nodes[route[j]], nodes[route[j+1]]) for j in range(len(route) - 1))
            all_distances.append(total_distance)
            
            if total_distance < min_distance:
                min_distance = total_distance
                best_route = route
            
            # 探索中の経路を逐次描画（グレーの線）
            fig = plot_tsp(nodes, route, title=f"検証中... ({i+1}/{total_perms} 通り)", line_color='gray')
            plot_placeholder.plotly_chart(fig, use_container_width=True)
            
            info_placeholder.info(f"**現在の経路:** {' ➔ '.join(route)} (距離: {total_distance:.2f})\n\n**暫定最短距離:** {min_distance:.2f}")
            time.sleep(animation_speed) # スライダーで設定したウェイト
            
        shortest_distance = min_distance
        
    else:
        with st.spinner("計算中..."):
            best_route, shortest_distance, all_distances = solve_tsp(nodes)
            
    st.success(f"**最終的な最短距離:** {shortest_distance:.3f}")
    st.info(f"**最終的な最短経路:** {' ➔ '.join(best_route)}")
    
    st.write("### 最短経路グラフ")
    fig = plot_tsp(nodes, best_route, title="TSP 最短経路", line_color='red')
    st.plotly_chart(fig, use_container_width=True)

    st.write("### 距離の分布（ヒストグラム）")
    hist_fig = plot_histogram(all_distances)
    st.plotly_chart(hist_fig, use_container_width=True)