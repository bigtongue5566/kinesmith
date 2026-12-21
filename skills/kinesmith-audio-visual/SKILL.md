---
name: kinesmith-audio-visual
description: Plan and review original background music for motion graphics, using Opusmith by default when available. Synchronize existing audio, scores, lyrics or vocals and preserve linked project sources.
---

# 音畫協作

## 原創配樂

1. **判斷範圍。** 使用者指定靜音、只用音效、沿用指定音軌或只改畫面時，遵守範圍，不自行新增或替換音樂。需要原創配樂時，從目前工作階段的 Skills 清單確認 Opusmith 作曲 Skill（例如 `opusmith:opusmith`）是否可用。除非使用者另有指定，可用就由主要 Agent 主動讀取並遵循該 Skill 作曲。不能用一般合成腳本取代這一步。不可用時沿用下列主題設計和試配流程，以可用的本機工具完成，說明實際方法及限制。若使用者指定必須用 Opusmith，缺少它時明確回報。
2. **把主題寫成可檢查的音樂選擇。** 從受眾、敘事目的及畫面節奏推導音樂。將使用者要求與推定區分記錄在 Motion Brief。在 `project.json` 填入 `music_brief` 和主要場景的 `intent`，涵蓋情緒走向、要避免的反效果、配器與節奏、具體試配判準。相同題材可有不同語氣，別只靠關鍵字指定曲風。參考[主題與試配範例](../../docs/opusmith.md#主題與試配)。
3. **交接並作曲。** 新作以 Visual-First 的 `kinesmith handoff <project.json> --require-music-brief --output <score-request.av.json>` 匯出需求，讀回實際時間與音樂提示，交給上述作曲流程。檔案寫出只代表已提出需求。使用 Opusmith 時以其 Creative Brief、樂譜與實際音訊完成交接，透過 Adapter 匯入可用資料，核對正式合成使用的 Master。修改既有聯合作品則沿用 Joint Creation 的版本與範圍。
4. **先試配再展開。** 選開場與一處情緒轉折，用同一段畫面比較預期和實作。方向不確定或收到「太柔和」等回饋時，短試兩種不同節奏、配器或力度的方案，匹配響度後比較。先檢查音符、配器、重音、瞬態、頻帶及畫面留白，對照目標與禁忌，若衝突就改寫並重做該段。單純加大音量不算修正。記錄時間點、證據、判斷與修訂理由。未實際聆聽時，聽感標為「未驗證」，保留可試聽片段。一般製作可自行選擇並繼續，只要求 Demo 時交付 Demo 即可。

## 既有音樂與同步

一般音訊不需 Opusmith。使用傳統訊號分析的 Energy、Onset、Frequency 及估計節拍，保留分析參數與來源 checksum；tempo estimator 結果標為估計，不能冒充樂譜拍點。讀 [audio-visual knowledge](../kinesmith/references/audio-visual.md)。

Opusmith 整合前讀 [Adapter 文件](../../docs/opusmith.md)，透過 Adapter 偵測 format、schema、可用檔案與功能。不要直接依外部 Plugin 內部 Python class 存取，不要綁死 package version；未知格式回報可用能力與降級原因。不能默默猜未知欄位或寫回原始音樂專案。

- Music-First：匯入實際 Opusmith 專案或公開 interchange，保存 score events、實際 master 長度、tempo map、offset 及來源關聯，再創作場景。
- Visual-First：依上方原創配樂流程交接。CLI 只傳遞資料，Skill 選擇由主要 Agent 負責。
- Joint Creation：讀回新版本，確認 parent/source checksums 與 revision request；只改獲授權的音樂或動畫範圍。原音樂資料不覆寫，保存雙方新版本關聯。

音樂 beat 以 tempo map 積分為秒數，再套明確 offset，再映射影格；meter 的拍數與 beat unit 不可混淆。主體音符結束與音檔尾音結束各自保存。不要為湊拍而裁掉使用者要求的片長。

歌詞依可取得 line／syllable／note／phoneme 時間製作 Lyric Video 或 Karaoke。USTX 音符是名義時間，不代表實際唱出的音素邊界；拼音分解或能量分析不是 forced alignment。缺精確資料可以依音符同步，但標為 `nominal`／`estimated`。聲庫、角色圖像與人聲渲染器分開查商用條款，渲染成功不代表有權商用。
