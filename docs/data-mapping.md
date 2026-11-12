# 来源与加工字段

来源版本固定为 `417923d442a793b3e92cc7e079dd4b73fe706c30`。ODS 保留源字段与原类型，并增加版本、文件名和记录位置。下表列出行为明细的主要转换，字段类型和中文说明见 `artifacts/catalog/full-fields.csv`，完整转换见 `src/warehouse/pipeline.py`。

| 来源 | 明细表 | 主要字段转换 |
|---|---|---|
| photo_play.parquet | dwd_photo_play | enter_timestamp → enter_ts；leave_timestamp → leave_ts；watch_ms 为离开与进入的毫秒差 |
| live_interaction.csv | dwd_live_view | live_play_start_timestamp → start_ts；live_play_end_timestamp → end_ts；play_duration → play_duration_ms；p_date → source_p_date |
| live_show.parquet | dwd_live_exposure | live_stream_id → live_id；show_timestamp → show_ts |
| live_like.csv | dwd_live_like | like_timestamp → like_ts；按直播编号关联唯一创作者 |
| live_comment.csv | dwd_live_comment | content → comment_content；comment_ts 从 Unix 毫秒转为时间戳 |
| live_share.csv | dwd_live_share | share_timestamp → share_ts |
| live_questionnaire.csv | dwd_live_questionnaire | 两道选择题保留 raw 原文并拆分选项数组；保存回答和关联状态 |
| photo_interaction.csv | dwd_photo_interaction_source | comment_stay_duration → comment_stay_duration_ms；保留来源互动汇总粒度 |

用户、创作者、视频和直播编号转为 BIGINT。无时区时间按 UTC 解释，Unix 毫秒保留绝对时刻，业务日期与小时使用 Asia/Shanghai。带发生时间的明细按 event_date 分区，问卷与短视频原始互动汇总按接入批次分区。

用户维度来自 user_id_set.csv，创作者维度来自 author_profile.csv，短视频维度来自 photo_meta.parquet，photo_id_set.csv 在 ODS 中保留公开视频编号集合。直播维度由 live_room_meta.parquet 生成，room_key 为直播编号、创作者与场次开始时刻的 SHA-256。四级类别来自 photo_tag.csv，category_key 为四级路径的 SHA-256，视频与类别通过关联表连接。日期维度覆盖 2026 年 3 月 4 日至 31 日。

DWS 以有效短视频播放和直播观看为输入，分别按日期与场景、用户、创作者、视频、直播场次和类别汇总。ADS 生成日趋势、周期排行、用户与创作者重合、观看时长分布、精确分位数、后续直播观看和质量结果。周期去重人数直接从有效观看明细计算。

后续直播观察以每日同一用户观看同一创作者的首次有效短视频结束时刻为起点，匹配严格晚于起点且不超过 24 或 168 小时的首次直播观看。观察截止至北京时间 2026 年 4 月 1 日零时，完整观察与观察不足分别计数。
