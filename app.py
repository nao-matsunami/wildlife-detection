"""
獣害検出AI デモアプリ
Himi AI Implementation Lab

トレイルカメラ映像からイノシシ・シカ・クマを検出するデモ
"""

import streamlit as st
from ultralytics import YOLO
from PIL import Image
import numpy as np
import cv2
import tempfile
import os

# ページ設定
st.set_page_config(
    page_title="獣害検出AI - 氷見AIラボ",
    page_icon="🦌",
    layout="wide"
)

# カスタムCSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1E3A5F;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .detection-box {
        background-color: #f0f7ff;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    .stat-card {
        background-color: #fff;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# 獣害対象の動物（COCO datasetのクラス + 日本語ラベル）
WILDLIFE_CLASSES = {
    'bear': {'ja': 'クマ', 'emoji': '🐻', 'danger': 'high'},
    'deer': {'ja': 'シカ', 'emoji': '🦌', 'danger': 'medium'},  # COCOにはないが追加
    'dog': {'ja': 'イヌ/タヌキ', 'emoji': '🐕', 'danger': 'low'},
    'cat': {'ja': 'ネコ/ヤマネコ', 'emoji': '🐱', 'danger': 'low'},
    'bird': {'ja': '鳥類', 'emoji': '🐦', 'danger': 'low'},
    'horse': {'ja': 'ウマ', 'emoji': '🐴', 'danger': 'low'},
    'sheep': {'ja': 'ヒツジ', 'emoji': '🐑', 'danger': 'low'},
    'cow': {'ja': 'ウシ/イノシシ', 'emoji': '🐄', 'danger': 'medium'},  # イノシシの代替
    'elephant': {'ja': 'ゾウ', 'emoji': '🐘', 'danger': 'high'},
}

# 危険度の色
DANGER_COLORS = {
    'high': '#ff4444',
    'medium': '#ffaa00', 
    'low': '#44aa44'
}

@st.cache_resource
def load_model():
    """YOLOv8モデルをロード"""
    model = YOLO('yolov8n.pt')  # nano model for speed
    return model

def detect_wildlife(image, model, confidence_threshold=0.25):
    """画像から動物を検出"""
    # PIL Image to numpy array
    img_array = np.array(image)

    # RGBA to RGB
    if len(img_array.shape) == 3 and img_array.shape[2] == 4:
        img_array = cv2.cvtColor(img_array, cv2.COLOR_RGBA2RGB)

    # RGB to BGR for OpenCV
    if len(img_array.shape) == 3 and img_array.shape[2] == 3:
        img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
    else:
        img_bgr = img_array
    
    # 検出実行
    results = model(img_bgr, conf=confidence_threshold)
    
    # 結果を解析
    detections = []
    for result in results:
        boxes = result.boxes
        for box in boxes:
            cls_id = int(box.cls[0])
            cls_name = model.names[cls_id]
            conf = float(box.conf[0])
            xyxy = box.xyxy[0].cpu().numpy()
            
            # 動物クラスかチェック
            if cls_name in WILDLIFE_CLASSES:
                wildlife_info = WILDLIFE_CLASSES[cls_name]
                detections.append({
                    'class': cls_name,
                    'class_ja': wildlife_info['ja'],
                    'emoji': wildlife_info['emoji'],
                    'danger': wildlife_info['danger'],
                    'confidence': conf,
                    'bbox': xyxy
                })
    
    return detections, results

def draw_detections(image, detections):
    """検出結果を画像に描画"""
    img_array = np.array(image.copy())
    
    for det in detections:
        x1, y1, x2, y2 = map(int, det['bbox'])
        danger_color = DANGER_COLORS[det['danger']]
        
        # BGR color for OpenCV
        color_rgb = tuple(int(danger_color[i:i+2], 16) for i in (1, 3, 5))
        color_bgr = color_rgb[::-1]
        
        # 矩形を描画
        cv2.rectangle(img_array, (x1, y1), (x2, y2), color_bgr, 3)
        
        # ラベル
        label = f"{det['class_ja']} {det['confidence']:.0%}"
        font_scale = 0.8
        thickness = 2
        (text_width, text_height), _ = cv2.getTextSize(
            label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness
        )
        
        # ラベル背景
        cv2.rectangle(
            img_array, 
            (x1, y1 - text_height - 10), 
            (x1 + text_width + 10, y1), 
            color_bgr, 
            -1
        )
        
        # ラベルテキスト
        cv2.putText(
            img_array, 
            label, 
            (x1 + 5, y1 - 5), 
            cv2.FONT_HERSHEY_SIMPLEX, 
            font_scale, 
            (255, 255, 255), 
            thickness
        )
    
    return Image.fromarray(img_array)

def main():
    # ヘッダー
    st.markdown('<p class="main-header">🦌 獣害検出AI デモ</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">トレイルカメラ映像から野生動物を自動検出 | 氷見AI実装ラボ</p>', unsafe_allow_html=True)
    
    # サイドバー
    with st.sidebar:
        st.header("⚙️ 設定")
        confidence = st.slider(
            "検出感度（信頼度閾値）",
            min_value=0.1,
            max_value=0.9,
            value=0.25,
            step=0.05,
            help="低いほど検出されやすくなりますが、誤検出も増えます"
        )
        
        st.divider()
        
        st.header("📋 検出可能な動物")
        for cls, info in WILDLIFE_CLASSES.items():
            danger_color = DANGER_COLORS[info['danger']]
            st.markdown(
                f"{info['emoji']} **{info['ja']}** "
                f"<span style='color:{danger_color}'>●</span>",
                unsafe_allow_html=True
            )
        
        st.divider()
        
        st.markdown("""
        ### 🏔️ 活用シーン
        - 農地への侵入検知
        - トレイルカメラ監視
        - 獣害対策の効果測定
        - 生態調査支援
        """)
    
    # メインコンテンツ
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("📤 画像アップロード")
        uploaded_file = st.file_uploader(
            "トレイルカメラの画像をアップロード",
            type=['jpg', 'jpeg', 'png', 'webp'],
            help="JPG, PNG, WEBP形式に対応"
        )
        
        # サンプル画像の説明
        if not uploaded_file:
            st.info("💡 テスト用にトレイルカメラで撮影された野生動物の画像をアップロードしてください")
    
    # モデルロード
    with st.spinner("AIモデルを準備中..."):
        model = load_model()
    
    if uploaded_file:
        # 画像読み込み
        image = Image.open(uploaded_file)
        
        with col1:
            st.image(image, caption="アップロード画像", use_container_width=True)
        
        # 検出実行
        with st.spinner("🔍 野生動物を検出中..."):
            detections, results = detect_wildlife(image, model, confidence)
        
        with col2:
            st.subheader("🎯 検出結果")
            
            if detections:
                # 結果画像
                result_image = draw_detections(image, detections)
                st.image(result_image, caption="検出結果", use_container_width=True)
                
                # 統計
                st.markdown("### 📊 検出サマリー")
                
                # 危険度別にカウント
                danger_counts = {'high': 0, 'medium': 0, 'low': 0}
                for det in detections:
                    danger_counts[det['danger']] += 1
                
                stat_cols = st.columns(4)
                with stat_cols[0]:
                    st.metric("検出数", len(detections))
                with stat_cols[1]:
                    st.metric("🔴 高危険", danger_counts['high'])
                with stat_cols[2]:
                    st.metric("🟡 中危険", danger_counts['medium'])
                with stat_cols[3]:
                    st.metric("🟢 低危険", danger_counts['low'])
                
                # 詳細リスト
                st.markdown("### 📋 検出詳細")
                for i, det in enumerate(detections, 1):
                    danger_color = DANGER_COLORS[det['danger']]
                    st.markdown(
                        f"""
                        <div class="detection-box">
                            <strong>{det['emoji']} {det['class_ja']}</strong><br>
                            信頼度: {det['confidence']:.1%} | 
                            危険度: <span style="color:{danger_color}">●</span> {det['danger'].upper()}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
            else:
                st.warning("⚠️ 野生動物は検出されませんでした")
                st.image(image, caption="（検出なし）", use_container_width=True)
                st.info("💡 検出感度を下げるか、別の画像をお試しください")
    
    # フッター
    st.divider()
    st.markdown("""
    <div style="text-align: center; color: #888; font-size: 0.9rem;">
        🏔️ 氷見AI実装ラボ | Himi AI Implementation Lab<br>
        <a href="https://himi-ai-lab.jp" target="_blank">himi-ai-lab.jp</a>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
