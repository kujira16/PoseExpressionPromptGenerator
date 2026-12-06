# Pose & Expression Prompt（ComfyUI カスタムノード）

ポーズ・表情・顔の向き・体の向き・カメラ・照明をドロップダウンから選ぶと、
自然な英文のプロンプトを出力する ComfyUI 用のカスタムノードです。

出力例：

> A young woman, standing upright, smiling gently, her face turned slightly toward the left of the frame, her body facing the camera. Medium shot from a low angle. Soft diffused light coming from the right side of the frame.

## インストール

1. ComfyUI を止めます。
2. このリポジトリを ComfyUI の `custom_nodes` フォルダにダウンロードします。
   ```
   cd ComfyUI/custom_nodes
   git clone https://github.com/kujira16/PoseExpressionPromptGenerator.git
   ```
   git を使わない場合は、GitHub の「Code → Download ZIP」で取得し、展開したフォルダを `custom_nodes` に入れてください。
3. ComfyUI を起動し、ブラウザの画面を再読み込みします。

追加のライブラリは必要ありません。

## 使い方

1. ノードを追加：キャンバスをダブルクリックして「Pose & Expression Prompt」を検索します。
2. 出力 `prompt` を、CLIP Text Encode などのテキスト入力につなぎます。
3. 各ドロップダウンで選びます。
   - `none`：その項目は文に入りません。
   - `random`：seed の値をもとにランダムに選びます。同じ seed なら同じ結果です。
4. `＋ add pose` / `＋ add expression` / `＋ add light` で項目を増やし、`－ remove …` で減らせます。
5. `subject` に「a young woman with long black hair」のように書くと、主語を置き換えられます。
   空なら gender に合わせて「A woman」などになります。
6. `extra` に書いた文（背景や画風など）は最後に付きます。

左右（left / right）はすべて「画面上の向き」です。

## 選択肢を増やすには

`pose_prompt/options.py` の表に1行追加すると、ドロップダウンに増えます。

## 複数人物

1. 「Pose & Expression Person」を人数分（最大4人）追加し、それぞれポーズや表情を選びます。
2. 「Multi-Person Prompt」を追加し、各 Person の `person` 出力を `person_1`〜`person_4` につなぎます。
3. Multi-Person Prompt で、各人物の位置（`position_1`〜`4`：left / center / right / foreground / background / none）と、
   カメラ・照明・`extra` を選びます。カメラと照明は画像全体で共通です。
4. Multi-Person Prompt の `prompt` 出力を CLIP Text Encode につなぎます。

出力例：

> Two people in the frame. On the left of the frame, a woman, standing upright and waving one hand, with a big bright smile. On the right of the frame, a man, sitting on a chair, his face turned slightly toward the left of the frame. Full body shot. Warm golden-hour sunlight.

人物どうしのやりとり（「they are holding hands」など）は `extra` に書いてください。

## 衣装

人物ごとに `outfit`（服の種類）と `outfit_color`（色）を選べます。`outfit_text` に
「a red plaid shirt and denim shorts」のように書くと、ドロップダウンの代わりにその文が使われます。
複数人物で2人以上に衣装を指定すると、「Each person wears a different outfit.」が自動で入り、服が似通いにくくなります。

## プロンプトを確認するには

ComfyUI 標準の「Preview as Text」ノードを追加し、`prompt` 出力をその `source` にもつなぐと、実行時に文が表示されます。
