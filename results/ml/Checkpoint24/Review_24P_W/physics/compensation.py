"""Plot the prespecified contrast and post hoc allocation. Takes an output directory."""
from figure import *
def plot(dest):
    d=rows(root/'grains.csv')
    e=rows(root/'attribution.csv')
    f=plt.figure(figsize=(9.2,4.75))
    txt(f,.048,.923,'Opposing grain contributions nearly cancel after wetting',15,navy,True)
    txt(f,.048,.853,'Post hoc decomposition   /   Simulated 32³ particles   /   History A   /   End of load at 240 s',9,slate)
    f.add_artist(plt.Line2D([.048,.954],[.804,.804],color=line,lw=1))
    txt(f,.048,.742,'A',11,teal,True);txt(f,.075,.742,'Signed contributions by network',10.5,navy,True)
    txt(f,.536,.742,'B',11,teal,True);txt(f,.564,.742,'Inside D240416',10.5,navy,True)
    ax=f.add_axes([.134,.224,.328,.357]);bx=f.add_axes([.631,.224,.321,.357])
    for a in (ax,bx):
        a.axvline(0,color=navy,lw=.8,zorder=2)
        a.grid(axis='x',color=line,lw=.65);a.set_axisbelow(True);a.tick_params(length=2.5,labelsize=8)
    labels=['D48','D240415','D240416','D240417']
    ax.axhspan(1.59,3.41,color='#EEF3F6',zorder=0)
    for i,r in enumerate(e):
        y=7-i
        for col,clr,lab in [('negative_uV','#76A6C8','Negative'),('positive_uV','#DB8958','Positive')]:
            ax.barh(y,float(r[col]),height=.68,color=clr,edgecolor='none')
        ax.plot(float(r['total_uV']),y,'o',ms=4.6,mfc=navy,mec='white',mew=.75)
    for x,lab,c in [(.137,'Negative','#76A6C8'),(.26,'Positive','#DB8958'),(.37,'Sum',navy)]:
        txt(f,x,.642,'●' if lab=='Sum'else '■',10,c);txt(f,x+.019,.642,lab,8.25)
    ax.set(yticks=range(8),yticklabels=[l+s for l in labels for s in (' · B',' · O')][::-1],ylim=(-.6,7.6),xlim=(-269,104),xticks=[-250,-150,-50,0,100],xlabel='Contribution to F − R (μV)')
    cur=[r for r in d if r['parent']=='240416']
    for i,w in enumerate('BO'):
        who=[r for r in cur if r['wall']==w]
        for j,r in enumerate(who):
            y=4-j+(.14 if i==0 else -.14)
            x=float(r['phi_uV'])
            color=slate if i==0 else teal
            bx.errorbar(x,y,xerr=[[x-float(r['min_marginal_uV'])],[float(r['max_marginal_uV'])-x]],color=color,fmt='o' if i==0 else 'D',ms=4.1,capsize=2,lw=1)
    txt(f,.63,.642,'●  B   Blocked',8.6,slate,True);txt(f,.795,.642,'◆  O   Wetted',8.6,teal,True)
    bx.set(yticks=range(5),yticklabels=[f"G{r['grain']}    {r['axis_R']} → {r['axis_F']}" for r in who][::-1],xlim=(-57,57),xticks=[-50,-25,0,25,50],ylim=(-.5,4.5),xlabel='Contribution per grain (μV)')
    txt(f,.048,.066,'B   Labels show the slow-axis change. Points average all orders of reassignment. Whiskers span individual marginal effects.',8.1,slate)
    for ext in ('pdf','svg','png'):f.savefig(dest/('compensation.'+ext),dpi=320,facecolor='white')
    plt.close(f)
if __name__=='__main__':plot(Path(sys.argv[1]))
