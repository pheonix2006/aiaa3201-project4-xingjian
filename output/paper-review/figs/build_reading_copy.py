"""Create a Chinese-language reading copy of the plates, preserving vector labels."""
from io import BytesIO
from pathlib import Path
from textwrap import wrap

import fitz
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

HERE=Path(__file__).resolve().parent
PACKAGE=HERE.parent
pages=[
 ('初始化','同一间餐厅，为什么起点会改变最后的画面？','../paper-assets/initialization.pdf',
  '每一行固定同一个测试位置，依次看实拍与各方法的输出。每组都使用64张训练照片并做2,000步高斯优化。室内先看餐桌和墙角，花坛再看建筑轮廓。',
  '室内的35张测试图上，Ω的三项指标逐图都优于COLMAP和普通VGGT。换到花坛，COLMAP的三项均值领先。这个对照比较了相机与几何构成的整个起点。'),
 ('未知位姿重建','142张照片到了，地图为什么还没有建好？','budget.pdf',
  '沿左图横轴看照片一张张进入系统。原门槛在第142张才建图，只有6个关键帧。降低门槛后，第87张就建图，最终收下13帧。每次整批建图或接纳一个增量帧各触发30步。',
  '右图把训练补到相同的2,000步。原门槛从12.48升到14.68 dB，低门槛从13.37变为13.24 dB。更早建图改变了相机、初始地图及采样，关键帧数量本身解释不了测试画质。'),
 ('两轮生成监督','一张修复过的二维照片，怎样改变三维模型？','overview.pdf',
  '左侧房间由ImageGen绘制，蓝色相机间的橙色相机表示插值位置。右侧为真实实验图，从左至右看当前场景渲染、GeoQuery修复图和权重。较暗区域在更新三维场景时受到较小的生成监督。',
  '沿反馈箭头看第二行。第一轮的结果已经更新了三维模型，第二轮在同一虚拟位置重新渲染和修复。最终效果要换到未参与训练的位置，与同相机实拍比较。'),
 ('深度与增点','照片上的一个像素，怎样找到它在空间中的位置？','seeding.pdf',
  '左图画的是示意射线。训练照片给出方向，已经对齐尺度的深度给出距离。算法把候选点投影到其他相机中，检查颜色和远近能否对上，再按优先级和空间重复情况筛选。',
  '右栏来自花坛首轮日志。45,056个候选像素中，11,112个同时满足优先级及跨视角支持条件，最终插入4,096个高斯。新点的初始颜色来自真实训练照片。'),
 ('实际增点位置','新增的4,096个点落在了哪里？','centers.pdf',
  '左图是花坛训练照片，中图是同一照片对齐后的相对逆深度，越亮表示估计越近。右图把全部11个已注册训练位置贡献的三维点投影到同一平面，橙色标出本轮增加的点。',
  '灰蓝色和橙色共用同一个坐标范围。为便于阅读，两轴均按原始点的第2至98百分位裁切。图中展示点的位置变化，准确度则需要独立的表面真值验证。'),
 ('同视角实拍对照','放大局部以后，什么变化值得相信？','geometry.pdf',
  '花坛各列依次为实拍、只加深度、再允许增点、再使用生成图。方框与第二行放大图选取相同区域。几种渲染的整体布局相近，小处差异要与全部测试位置的统计一起判断。',
  '看道路末视角。实拍中道路清晰，后三列仍有大范围漂浮和条状结构。它解释了为什么花坛的细节收益不能直接推广为普遍修复几何。'),
 ('像素误差图','改动影响了画面的哪些位置？','pixel-changes.pdf',
  '每行固定一台测试相机。中图比较只用深度和加入新点，右图比较加入新点与进一步使用生成视图。蓝绿色表示相对实拍的平均像素误差下降，橙色表示误差上升。两行共用相同色标，超过范围的值显示为端点颜色。',
  '同一张图里可以同时看到改善和退步。这里使用保存的八位RGB画面逐像素相减，颜色只表示像素误差的变化；感知指标和大范围结构失败须结合其他图一起判断。'),
 ('逐项对照','哪项改动带来的收益最大？','contributions.pdf',
  '从左到右分别看像素接近度、局部结构相似度和感知误差。每个小表内部的三列，都把当前方案减去前一个方案。蓝绿色统一表示有利变化；感知误差这一项数值降低才算改善。',
  '看花坛的感知误差一行。加入深度后变化很小，增点使误差降低约0.0144，再使用生成图时回升约0.0013。室内使用生成图后的三项均值则都有改善。'),
 ('重复实验','花坛的增点收益会不会只出现在一次训练里？','multiseed.pdf',
  '每一行配对使用相同的后续优化随机种子，比较可以增点与只加深度的模型。左图每个点小于零，表示一组训练结束后平均感知误差下降。右图把差值展开到每一张照片。',
  '四组种子的原测试位置156/156次改善，同轨迹另取视角95/96次改善。它说明花坛新视角渲染上的收益在这些设置下稳定。接下来沿用增点规则，换到卡车场景再做一组配对实验。'),
 ('卡车跨场景复核','沿用花坛的规则，卡车场景在哪里增加了点？','../evidence/truck/truck_points.pdf',
  '9张稀疏输入中有8台相机注册成功。蓝点和连线表示这些训练位置，橙色是各轮真正加进模型的新中心。两轮各加入4,096个高斯，中心总数从58,090增至66,282。',
  '两组使用同一个2,000步起点、同样的真实照片及深度约束。每轮做500步更新，固定配对种子2001和2002。起点及四个轮次模型均在同一张RTX 4070 Laptop上重新评分，共160张测试渲染。'),
 ('卡车跨场景复核','加入新点之后，车的形状和画面细节怎样变化？','../evidence/truck/truck_fixed.pdf',
  '固定看首、中、末三个测试相机。第二行实拍中卡车清晰可见，三个重建版本仍有大片漂浮物。首尾位置保留了车身，但边缘和背景仍与实拍有差距。',
  '第二轮增点比只用深度的感知误差低0.00218，32张中22张改善；PSNR低0.0183 dB，SSIM低0.00202。一个新的场景和一组配对种子重现了感知变化的方向，幅度小于花坛，结构问题仍存在。'),
]
pdfmetrics.registerFont(TTFont('Yahei','C:/Windows/Fonts/msyh.ttc',subfontIndex=0))
pdfmetrics.registerFont(TTFont('YaheiB','C:/Windows/Fonts/msyhbd.ttc',subfontIndex=0))

def lines(c,text,x,y,width,size,color):
    c.setFont('Yahei',size);c.setFillColor(HexColor(color))
    line=''
    for ch in text:
        if pdfmetrics.stringWidth(line+ch,'Yahei',size)>width:
            c.drawString(x,y,line);y-=size*1.64;line=''
        line+=ch
    c.drawString(x,y,line)

def build():
    mem=BytesIO();w,h=756,520;c=Canvas(mem,pagesize=(w,h))
    c.setTitle('从照片到三维场景 · 实验读图手册')
    for i,(k,title,src,first,last) in enumerate(pages,1):
        c.setFillColor(HexColor('#007977'));c.setFont('YaheiB',10)
        c.drawString(34,489,f'计算机视觉  /  题目四    ·    {k}')
        c.setFillColor(HexColor('#15334b'));c.setFont('YaheiB',20);c.drawString(34,449,title)
        c.setStrokeColor(HexColor('#c6d9db'));c.line(34,430,722,430)
        lines(c,first,34,125,688,11.4,'#314d5d')
        lines(c,last,34,71,688,11.4,'#18394a')
        c.setFont('Yahei',8);c.setFillColor(HexColor('#546b78'));c.drawString(34,16,'AIAA3201  ·  项目组内部审核版');c.drawRightString(722,16,f'{i} / {len(pages)}')
        c.showPage()
    c.save();doc=fitz.open(stream=mem.getvalue(),filetype='pdf')
    for page,(_,_,src,_,_) in zip(doc,pages):
        with fitz.open((HERE/src).resolve()) as art:
            page.show_pdf_page(fitz.Rect(34,106,722,360),art,0)
    doc.save(PACKAGE/'实验读图手册.pdf',garbage=4,deflate=True)

if __name__=='__main__':build()
