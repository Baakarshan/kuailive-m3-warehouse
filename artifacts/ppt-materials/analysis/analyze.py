import json
from pathlib import Path
import duckdb
import pandas as pd

HERE = Path(__file__).resolve().parents[1] / 'data/revised'
PROJECT = HERE.parents[3]
RAW = PROJECT/'data/raw/417923d442a793b3e92cc7e079dd4b73fe706c30'
ADS = PROJECT/'data/publish/full/20261112T065055Z-dc613c'
con = duckdb.connect()
con.execute("SET threads=4")
con.execute("SET memory_limit='5GB'")
con.execute("SET temp_directory=?", [str(HERE/'duckdb-temp')])
counts = ['like_cnt','comment_cnt','send_gift_cnt','send_gift_num','follow_author_cnt','cancel_follow_author_cnt','share_cnt','report_live_cnt']
casts = ','.join(f'try_cast({c} as BIGINT) {c}' for c in ['user_id','author_id','live_id','is_auto_play','is_follow_enter','is_follow_leave',*counts])
raw_sql_path = str(RAW/'live_interaction.csv').replace("'", "''")
con.execute(f"""CREATE VIEW live AS
 SELECT *, (like_cnt>0 OR comment_cnt>0 OR send_gift_cnt>0 OR share_cnt>0 OR follow_author_cnt>0) positive_interaction
 FROM (SELECT {casts}, live_source_category, enter_live_action,
 try_cast(play_duration AS BIGINT) duration_ms,
 try_cast(live_play_start_timestamp AS TIMESTAMP) start_utc,
 try_cast(live_play_end_timestamp AS TIMESTAMP) end_utc
 FROM read_csv('{raw_sql_path}',header=true,all_varchar=true))
 WHERE user_id IS NOT NULL AND live_id IS NOT NULL AND duration_ms>=0
 AND start_utc>=TIMESTAMP '2026-03-03 16:00:00'
 AND start_utc<TIMESTAMP '2026-03-31 16:00:00'
 AND end_utc>=start_utc AND end_utc<=TIMESTAMP '2026-03-31 16:00:00'
 AND {' AND '.join(f'({c} IS NULL OR {c}>=0)' for c in counts)}
 """)
valid_positive = ' AND '.join(f'{c} IS NOT NULL' for c in ['like_cnt','comment_cnt','send_gift_cnt','share_cnt','follow_author_cnt'])
q = f"""SELECT GROUPING_ID(live_source_category,is_auto_play,is_follow_enter) grouping_key,
 live_source_category,is_auto_play,is_follow_enter,count(*) view_count,
 count(distinct user_id) viewer_count,sum(duration_ms) watch_ms,
 median(duration_ms)/1000 median_seconds,
 sum(CASE WHEN duration_ms<10000 THEN 1 ELSE 0 END) short_view_count,
 sum(CASE WHEN {valid_positive} THEN 1 ELSE 0 END) positive_valid_count,
 sum(CASE WHEN {valid_positive} AND positive_interaction THEN 1 ELSE 0 END) positive_view_count,
 sum(CASE WHEN is_follow_enter=0 THEN 1 ELSE 0 END) unfollowed_enter_count,
 sum(CASE WHEN is_follow_enter=0 AND is_follow_leave=1 THEN 1 ELSE 0 END) newly_followed_view_count
 FROM live GROUP BY GROUPING SETS ((),(live_source_category),(is_auto_play),(is_follow_enter))"""
summary=con.execute(q).fetchdf()
summary.to_csv(HERE/'live-groups.csv',index=False)
total=summary[summary.grouping_key==7].iloc[0]
old=pd.read_parquet(ADS/'ads_overview_day.parquet')
expected=old[old.domain=='live'][['view_count','watch_ms']].sum()
assert int(total.view_count)==int(expected.view_count)==35806596
assert int(total.watch_ms)==int(expected.watch_ms)
creators=pd.read_parquet(ADS/'ads_creator_rank.parquet')
creators=creators[(creators.period_id=='all:2026-03-04:2026-03-31')&(creators.domain=='live')].copy()
assert len(creators)==5000
creators['interaction_ratio']=creators.interaction_view_count/creators.interaction_valid_view_count
creators['average_seconds']=creators.watch_ms/creators.view_count/1000
con.register('selected_creators',creators[['author_id']])
creator_positive=con.execute(f"""SELECT l.author_id,count(*) checked_view_count,
 count(distinct user_id) checked_viewer_count,sum(duration_ms) checked_watch_ms,
 sum(CASE WHEN {valid_positive} THEN 1 ELSE 0 END) positive_valid_count,
 sum(CASE WHEN {valid_positive} AND positive_interaction THEN 1 ELSE 0 END) positive_view_count
 FROM live l INNER JOIN selected_creators USING(author_id) GROUP BY l.author_id""").fetchdf()
creators=creators.merge(creator_positive,on='author_id',validate='one_to_one')
assert (creators.view_count==creators.checked_view_count).all()
assert (creators.viewer_count==creators.checked_viewer_count).all()
assert (creators.watch_ms==creators.checked_watch_ms).all()
creators['positive_ratio']=creators.positive_view_count/creators.positive_valid_count
creators.to_csv(HERE/'live-creators-top5000.csv',index=False)
cat=pd.read_parquet(ADS/'ads_category_rank.parquet')
cat=cat[(cat.period_id=='all:2026-03-04:2026-03-31')&(cat.level==1)].copy()
cat['complete_ratio']=cat.complete_play_count/cat.complete_flag_count
cat['average_seconds']=cat.watch_ms/cat.view_count/1000
cat.to_csv(HERE/'category-level1.csv',index=False)
follow=pd.read_parquet(ADS/'ads_cross_domain_followup_day.parquet')
cut=follow[(follow.window_hours==168)&(follow.eligible_anchor_count>0)].anchor_date.max()
common=follow[follow.anchor_date<=cut].groupby('window_hours')[['eligible_anchor_count','matched_anchor_count']].sum()
assert common.eligible_anchor_count.nunique()==1
common['ratio']=common.matched_anchor_count/common.eligible_anchor_count
common.to_csv(HERE/'followup-common-window.csv')
out={'source_revision':RAW.name,'ads_version':ADS.name,'live_count':int(total.view_count),'live_watch_ms':int(total.watch_ms),'median_seconds':float(total.median_seconds),'short_view_ratio':float(total.short_view_count/total.view_count),'positive_view_ratio':float(total.positive_view_count/total.positive_valid_count),'creator_scope':'已发布快照中完整观察期观看次数前5000名直播创作者','common_anchor_last_date':str(cut),'common_followup':common.reset_index().to_dict('records')}
(HERE/'analysis-checks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(json.dumps(out,ensure_ascii=False,indent=2),flush=True)
print(summary.to_string(index=False),flush=True)
