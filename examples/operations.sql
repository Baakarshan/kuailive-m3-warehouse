-- 每日两域的观看次数、活跃用户与观看小时。
SELECT stat_date AS `日期`,
       domain AS `内容类型`,
       view_count AS `观看次数`,
       viewer_count AS `活跃用户`,
       ROUND(watch_ms / 3600000.0, 1) AS `观看小时`
FROM klm3_{profile}_ads.ads_overview_day
ORDER BY stat_date, domain;

-- 完整区间内的共同用户和共同创作者。
SELECT entity AS `对象`,
       photo_count AS `短视频`,
       live_count AS `直播`,
       intersection_count AS `共同数量`,
       union_count AS `合并去重数量`
FROM klm3_{profile}_ads.ads_cross_domain_period
WHERE period_id LIKE 'all:%'
ORDER BY entity;

-- 按完整观察起点重新计算24小时与7天后续观看比例。
SELECT window_hours AS `窗口小时`,
       SUM(eligible_anchor_count) AS `完整观察起点`,
       SUM(matched_anchor_count) AS `匹配起点`,
       SUM(censored_anchor_count) AS `观察不足`,
       ROUND(SUM(matched_anchor_count) / NULLIF(SUM(eligible_anchor_count), 0), 6) AS `后续观看比例`
FROM klm3_{profile}_ads.ads_cross_domain_followup_day
GROUP BY window_hours
ORDER BY window_hours;
