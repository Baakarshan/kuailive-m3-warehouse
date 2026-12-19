from pathlib import Path
import json
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter, FuncFormatter, MaxNLocator

P=Path(__file__).resolve().parents[1] / 'data/revised'
plt.rcParams.update({'font.family':'PingFang SC','font.size':17,'axes.labelsize':18,'xtick.labelsize':16,'ytick.labelsize':16,'axes.edgecolor':'#AAB4C0','axes.labelcolor':'#243447','text.color':'#243447','xtick.color':'#536171','ytick.color':'#536171','axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none','pdf.fonttype':42})
def save(fig,name):
 for ext in ['png','svg','pdf']:fig.savefig(P/(name+'.'+ext),dpi=240,facecolor='white')
 plt.close(fig)

d=pd.read_csv(P/'live-groups.csv');total=d[d.grouping_key==7].iloc[0]
s=d[d.grouping_key==3].nlargest(6,'view_count').copy()
labels={'follow':'关注页','featured_feed':'精选流','find_feed':'发现流','nearby':'同城','other':'其他','search':'搜索'}
s['label']=s.live_source_category.map(labels)
s['share']=s.view_count/total.view_count*100
s['positive']=s.positive_view_count/s.positive_valid_count*100
fig,axes=plt.subplots(1,2,figsize=(12.6,4.8),gridspec_kw={'width_ratios':[1.2,1]})
fig.subplots_adjust(left=.095,right=.95,top=.94,bottom=.18,wspace=.32)
y=list(range(len(s)))
for ax,field,color,title in zip(axes,['share','positive'],['#D9824B','#8172B3'],['占全部直播观看的比例','发生正向互动的观看比例']):
 ax.barh(y,s[field],height=.52,color=color)
 ax.set_yticks(y,s.label if ax==axes[0] else ['']*len(s));ax.invert_yaxis();ax.set_xlabel(title,labelpad=12)
 ax.xaxis.set_major_formatter(PercentFormatter(100,decimals=0));ax.xaxis.set_major_locator(MaxNLocator(4));ax.set_xlim(0,s[field].max()*1.22)
 ax.grid(axis='x',alpha=.2);ax.set_axisbelow(True);ax.spines['left'].set_visible(False);ax.tick_params(axis='y',length=0)
 for yy,v in zip(y,s[field]):ax.text(v+s[field].max()*.025,yy,f'{v:.1f}%',va='center',fontsize=17)
save(fig,'live-entry-comparison')

c=pd.read_csv(P/'live-creators-top5000.csv'); c=c[c.positive_valid_count>=100]
fig,ax=plt.subplots(figsize=(12.6,4.8));fig.subplots_adjust(left=.095,right=.965,top=.94,bottom=.2)
ax.scatter(c.viewer_count,c.positive_ratio*100,s=11,alpha=.38,color='#D9824B',edgecolors='none',rasterized=False)
ax.set_xscale('log');ax.set_xticks([10,30,100,300,1000,3000,10000],['10人','30人','100人','300人','1千人','3千人','1万人']);ax.minorticks_off()
ax.set_xlabel('公开样本内去重观众（对数刻度）',labelpad=10);ax.set_ylabel('发生正向互动的观看比例')
ax.yaxis.set_major_formatter(PercentFormatter(100,decimals=0));ax.grid(alpha=.2);ax.set_axisbelow(True);ax.set_ylim(bottom=0)
save(fig,'creator-coverage-interaction')

f=pd.read_csv(P/'followup-common-window.csv');fig,ax=plt.subplots(figsize=(12.6,4.8));fig.subplots_adjust(left=.095,right=.96,top=.92,bottom=.2)
ax.bar(['24小时','7天'],f.ratio*100,width=.42,color=['#B5A9D3','#8172B3'])
ax.set_ylim(0,5);ax.set_ylabel('后续观看同一创作者直播的比例');ax.yaxis.set_major_formatter(PercentFormatter(100,decimals=0));ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
for i,v in enumerate(f.ratio*100):ax.text(i,v+.13,f'{v:.2f}%',ha='center',fontsize=26,color='#8172B3')
save(fig,'followup-common-window')

stats={'creator_points':len(c),'creator_positive_ratio_median':float(c.positive_ratio.median()),'creator_viewer_count_median':float(c.viewer_count.median()),'entry_six_view_share':float(s.view_count.sum()/total.view_count)}
(P/'figure-checks.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2));print(stats)
