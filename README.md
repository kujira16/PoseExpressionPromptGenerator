# Pose & Expression Prompt（ComfyUI カスタムノード）

ポーズ・表情・顔と体の向き・髪・衣装・メイク・カメラ・照明をドロップダウンから選ぶと、
自然な英文のプロンプトを出力する ComfyUI 用のカスタムノードです。
Krea などの自然文に強いモデル向けに作っています。

![1人用ノード](docs/single_person.png)

出力例：

> A young woman with long black hair, smiling gently, wearing a light summer dress in white, standing upright and waving one hand, her face turned slightly toward the left of the frame, her body facing the camera. Medium shot from a low angle. Soft diffused light coming from the right side of the frame. A sunny park in the background.

## インストール

1. ComfyUI を止めます。
2. ComfyUI の `custom_nodes` フォルダにこのリポジトリを入れます。
   ```
   cd ComfyUI/custom_nodes
   git clone https://github.com/kujira16/PoseExpressionPromptGenerator.git
   ```
   git を使わない場合は、GitHub の「Code → Download ZIP」で取得し、展開したフォルダを `custom_nodes` に入れてください。
3. ComfyUI を起動し、ブラウザの画面を再読み込みします。

追加のライブラリは必要ありません。

### 更新するとき

`custom_nodes/PoseExpressionPromptGenerator` フォルダで `git pull` を実行し、ComfyUI を再起動してブラウザを再読み込みします。
ZIP で入れた場合は、フォルダを新しいものに入れ替えてください。

## サンプルワークフロー

左のサイドバーの「Templates」を開くと、カスタムノードの欄に次の5つが入っています
（`example_workflows` フォルダの JSON を ComfyUI の画面にドラッグ＆ドロップしても開けます）。

| ファイル | 内容 |
| --- | --- |
| `single_person.json` | 1人用ノード → Preview as Text |
| `two_people.json` | Person ノード2つ → Multi-Person Prompt → Preview as Text |
| `partial_edit.json` | 読み込んだ画像の、塗った部分だけを Krea 2 Turbo で描き直す（[画像の一部を編集する](#画像の一部を編集する)） |
| `partial_edit_lora.json` | 同じことを、Krea 2 Identity Edit の LoRA と指示文で行う（[LoRA を使って編集する](#lora-を使って編集する)） |
| `partial_edit_auto.json` | LoRA 版と同じ編集を、範囲を塗らずに行う（[塗らずに編集する](#塗らずに編集する)） |

上の2つは文を確認するためのものです。画像を作るときは、`prompt` 出力をいつもの Krea のワークフローの
CLIP Text Encode（テキスト入力）につないでください。

## ノード一覧

| ノード名 | 用途 |
| --- | --- |
| Pose & Expression Prompt | 1人の画像用。人物・カメラ・照明をまとめて1つのノードで指定します |
| Pose & Expression Person | 複数人物用の1人分。`person` 出力を Multi-Person Prompt につなぎます |
| Multi-Person Prompt | Person ノードを最大4人分まとめ、位置・カメラ・照明を加えて1つの文にします |
| Crop Edit Area | 画像の塗った部分を、周りごと切り出して拡大します |
| Edit Instruction | 変えたい項目を選ぶと「Give the woman long black hair.」のような編集の指示文を出力します。編集用 LoRA 向けです |
| Choose Edit Area | 塗った範囲があればそれを、なければ自動で見つけた範囲を使います |
| Paste Edit Area | 描き直した部分を元の画像に戻します |

ノードはキャンバスをダブルクリックして名前で検索すると追加できます（カテゴリは `prompt/pose & expression`、画像編集用の2つは `image/partial edit`）。

## 使い方

### 共通のルール

- `none`：その項目は文に入りません。
- `random`：`seed` の値をもとにランダムに選びます。同じ `seed` なら同じ結果です。
  `control after generate` を `fixed` にすると seed が固定され、`randomize` にすると実行のたびに変わります。
- 左右（left / right）はすべて「画面上の向き」です。
- `＋ add pose` / `＋ add expression` / `＋ add light` で項目を増やし、`－ remove …` で減らせます
  （ポーズ最大4、表情最大3、ライト最大3）。

### 人物

| 欄 | 内容 |
| --- | --- |
| `gender` | woman / man / girl / boy / person。her・his・their の使い分けにも使います |
| `subject` | 主語を自由に書けます（例：a young woman with long black hair）。空なら「A woman」など |
| `pose_1`〜 | ポーズ。複数選ぶと「standing upright and waving one hand」のようにつながります |
| `expression_1`〜 | 表情 |
| `face_direction` / `body_direction` | 顔の向き・体の向き |
| `outfit` / `outfit_color` | 衣装の種類と色 |
| `outfit_text` | 衣装を自由に書く欄。書くとドロップダウンの代わりに使われます |
| `hair_length` / `hair_style` / `hair_color` | 髪の長さ・髪型・髪色。「with long wavy black hair」「with long blonde hair tied in a ponytail」のようにつながります |
| `makeup` | メイク（no makeup＝すっぴん、natural、heavy＝ケバめ など） |
| `glasses` | 眼鏡（round frame＝丸いフレーム、thin metal frame＝細いメタルフレーム、rimless＝縁なし など） |
| `ethnicity` | 人種・国籍（Japanese、Korean、Caucasian など）。「a Japanese woman」のように主語に入り、文の最後にも「with distinctly Japanese facial features」と念押しが入ります。subject を自分で書いた場合は、その前に付きます |
| `eye_color` | 瞳の色（dark brown、hazel、green、blue、gray、heterochromia＝オッドアイ など） |
| `age` | 年齢（20s〜60s）。「a woman in her forties」のように主語の直後に入ります。girl / boy を選んでいても woman / man になります |
| `age_value` | 年齢を数字で直接指定（0 = 使わない）。入れると `age` より優先され「a 45-year-old woman」のようになります。18未満は18になります |
| `skin_texture` | 肌の質感（natural＝自然、smooth (soft wrinkles)＝シワが目立たない、flawless＝つるつる、freckles＝そばかす など） |
| `skin_color` | 肌の色（porcelain＝色白、fair、light beige、olive、brown、deep など）。生まれつきの肌の色で、日焼けは `tan` で別に選べます |
| `tan` | 日焼けの具合を6段階で（1 fair＝日焼けなし 〜 4.5 dark tan 〜 5 very dark tan＝真っ黒に日焼け） |

### カメラ・照明・その他

| 欄 | 内容 |
| --- | --- |
| `shot` | 写す範囲（close-up、full body など）。`full body` と `wide shot` は頭からつま先までが入るように、文の先頭に入ります。縦長の画像サイズにすると、より確実です |
| `angle` | 撮る高さ・角度（low angle、high angle など） |
| `light_1_position` / `light_1_quality`〜 | 光の位置と光の質。ライトごとに1文になります |
| `background` | 背景（living room＝リビング、bedroom＝寝室、kitchen＝キッチン、beach＝海辺 など）。人物の後に「Set in a cozy living room ….」の1文が入ります |
| `quality` | 画像の品質（raw photo、8k resolution、raw photo + 8k、DSLR 50mm、film photo、polaroid、black and white、nostalgic、1970s、1980s など）。プロンプトの最後に入ります |
| `extra` | 画風など、最後に付け足したい文。背景を自由に書きたいときもここへ |

## 複数人物

![2人用のつなぎ方](docs/two_people.png)

1. 「Pose & Expression Person」を人数分（最大4人）追加し、それぞれポーズ・表情・衣装を選びます。
2. 「Multi-Person Prompt」を追加し、各 Person の `person` 出力を `person_1`〜`person_4` につなぎます。
3. Multi-Person Prompt で、各人物の位置（`position_1`〜`4`：left / center / right / foreground / background / none）と、
   カメラ・照明・`background`・`extra` を選びます。カメラ・照明・背景は画像全体で共通です。
4. Multi-Person Prompt の `prompt` 出力を CLIP Text Encode につなぎます。

出力例：

> Two people in the frame. Each person wears a different outfit. On the left of the frame, a woman, with a big bright smile, wearing a light summer dress in white, standing with hands on hips, her body angled three-quarters toward the right of the frame. On the right of the frame, a man, with a confident smirk, wearing a leather jacket in black, leaning against a wall, his body angled three-quarters toward the left of the frame. Full body shot from eye level. Warm golden-hour sunlight coming from the front left of the frame at 45 degrees. A city street at sunset.

- 2人以上に衣装を指定すると「Each person wears a different outfit.」が自動で入り、服が似通いにくくなります。
- 人物どうしのやりとり（「they are holding hands」など）は `extra` に書いてください。
- Person ノードの `text` 出力からは、その人物だけの文が出ます。

## 画像の一部を編集する

![部分編集のワークフロー](docs/partial_edit.png)

読み込んだ画像のうち、塗った部分だけを Krea 2 Turbo で描き直します。塗っていない部分は元の画像のまま残ります
（塗った部分のふちは、なじませるために `grow` と `feather` の分だけ外側まで変わります）。
追加のモデルや、ほかのカスタムノードは必要ありません。

1. Templates から `partial_edit` を開き、左の3つの Load ノードで、いつも使っている Krea 2 Turbo のファイルを選びます。
2. Load Image で画像を選びます。
3. Load Image の画像を右クリックして「Open in MaskEditor」を開き、変えたい部分を少し広めに塗って保存します。
4. Pose & Expression Prompt で、**塗った部分に描きたい内容**を選びます。変えない項目は `none` のままにします。
   人物以外を描くときは、`subject` に「a red ceramic vase with white flowers」のように書きます。
5. 実行します。

いちばん効くのは KSampler の `denoise` です。最初は 0.85 で試してください。

| 結果 | 直し方 |
| --- | --- |
| あまり変わらない | `denoise` を 0.9〜1.0 に上げる |
| 変わりすぎる・別人になる | `denoise` を 0.6〜0.75 に下げる。表情を変えるときは、顔全体ではなく口や目だけを塗る |
| 周りとなじまない・境目が見える | `surroundings` か `feather` を上げる |

Crop Edit Area の設定：

| 欄 | 内容 |
| --- | --- |
| `grow` | 塗った部分を外側に広げる幅（元画像のピクセル数） |
| `feather` | ふちをぼかして、なじませる幅（元画像のピクセル数） |
| `surroundings` | 周りをどこまでモデルに見せるか。2.0 なら塗った部分の縦横2倍の範囲 |
| `working_size` | 描き直すときの大きさ。1024 なら約 1024×1024。大きいほど細かく、遅くなり、VRAM も多く使います |
| `if_unpainted` | 何も塗っていないときの動作。`show an error`＝エラーで知らせる、`edit the whole picture`＝画像全体を対象にする |

### LoRA を使って編集する

`partial_edit_lora` は、[Krea 2 Identity Edit](https://huggingface.co/conradlocke/krea2-identity-edit) の LoRA で編集するワークフローです。
モデルが元の画像を見ながら描き直すので、上の `partial_edit` よりも本人らしさを保ちやすい方法です。

準備（最初に1回だけ）：

1. ComfyUI-Manager で `comfyui-krea2edit`（2.0.0 以降）を入れます。手動なら `custom_nodes` で
   `git clone https://github.com/lbouaraba/comfyui-krea2edit` を実行します。
2. LoRA を配布ページから入手し、`ComfyUI/models/loras` に入れます。

| LoRA | 向いている用途 |
| --- | --- |
| `krea2_general_edit_v2` | 表情・髪・服・背景などの部分編集（おすすめ） |
| `krea2_identity_edit_v2` | 同じ人物を別の場面やポーズで描き直す |
| `krea2_identity_edit_v1_2` | 旧版。1つで両方に使えます |

容量の小さい `_r128`、`_r64` 版も使えます。LoRA は個人・非商用なら無料で、商用利用には作者の許可が必要です。

使い方は `partial_edit` とほぼ同じですが、Edit Instruction では「描きたい内容」ではなく**変えたい項目だけ**を選びます。
選択肢にない編集は `instruction` に英語で書きます（例：`Remove the cup from the table.`）。
何も塗らなければ画像全体が対象になります。大きな画像は縮小して描き直すので、画質を保つには範囲を塗ってください。

| 結果 | 直し方 |
| --- | --- |
| 指示どおりに変わらない | Krea2 Edit (source patch) の `ref_boost` を 4 から 2 や 1 に下げる。塗る範囲を広げる |
| 顔が似ない | `ref_boost` を 6 くらいに上げる。`grounding_px` を 1024 にする |
| 物や人が消えない | モデルを Krea 2 **Raw** にして、KSampler を `steps` 20、`cfg` 3 にする |

読み込む画像は実在の人物かもしれないため、Edit Instruction の衣装には水着を入れていません。
他人の写真を編集するときは、本人の許可を得てください。

### 塗らずに編集する

`partial_edit_auto` は、変えたい場所を SAM 3 が自動で見つけるワークフローです。LoRA 版の準備に加えて、
[sam3.1_multiplex_fp16.safetensors](https://huggingface.co/Comfy-Org/sam3.1/tree/main/checkpoints)（約1.6GB）を
`ComfyUI/models/checkpoints` に入れてください。SAM 3 用のカスタムノードは不要です（ComfyUI 本体に入っています）。

Load Image で画像を選び、Edit Instruction で変えたい項目を選んで実行するだけです。範囲は次のように決まります。

| 選んだ項目 | 編集される範囲 |
| --- | --- |
| 表情・メイク・眼鏡・瞳の色・肌の質感 | 顔 |
| 顔の向き | 顔と髪 |
| 髪色 | 髪 |
| 髪の長さ・髪型・日焼け | 人物全体 |
| 衣装 | 服・腕・脚 |
| ポーズ・体の向き・背景・照明・`instruction` | 画像全体 |

- 自分で決めるときは `area` に英語で書きます（例：`cup`、`left hand`）。`cup, plate` のように複数も書けます。
- 1つの言葉につき見つけるのは1か所です。複数見つけたいときは `cup:3` のように数を付けます。
- Load Image で範囲を塗ると、塗った範囲が優先されます。
- 「見つかりませんでした」と出たら、SAM3 Detect の `threshold` を 0.3 くらいに下げてください。

## プロンプトを確認するには

ComfyUI 標準の「Preview as Text」ノードを追加し、`prompt` 出力をその `source` にもつなぐと、実行時に文が表示されます。

## 困ったとき

| 症状 | 対処 |
| --- | --- |
| ノードが検索に出てこない | ComfyUI を再起動したか確認し、起動時のログに `PoseExpressionPromptGenerator` の読み込みエラーがないか見てください |
| `＋ add` ボタンが出ない、count の数字欄が見えている | ブラウザを再読み込み（Ctrl+Shift+R）してください。ボタンがなくても、`pose_count` などの数字を直接変えれば同じように使えます |
| 更新後に新しい欄が出ない | 古いノードを削除して追加し直すか、ブラウザを再読み込みしてください |

## 選択肢を増やすには

`pose_prompt/options.py` を開き、該当する表（`POSES`、`EXPRESSIONS`、`OUTFITS` など）に
`"表示名": "英語のフレーズ",` の形で1行追加し、ComfyUI を再起動します。
`her` と書いた部分は、gender に合わせて his / their に自動で変わります。

## 開発者向け

文を組み立てる処理は `pose_prompt/builder.py`、ボタンは `web/js/pose_expression_prompt.js` にあります。
テストは次のコマンドで実行できます。

```
python -m unittest discover -s tests
```
