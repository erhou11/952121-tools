#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""952121 工具库（扩展批次3）—— 在线图片工具（纯前端 canvas）"""

def _img(w):
    return "var f=document.getElementById('f').files[0];if(!f){document.getElementById('out').textContent='请选择图片';return}var r=new FileReader();r.onload=function(){var i=new Image();i.onload=function(){" + w + "};i.src=r.result};r.readAsDataURL(f)"

JS_EXTRA3 = {
 "image-resizer": _img("var w=+document.getElementById('w').value;var c=document.createElement('canvas');c.width=w;c.height=Math.round(i.height*w/i.width);c.getContext('2d').drawImage(i,0,0,c.width,c.height);var u=c.toDataURL('image/jpeg',.85);var a=document.createElement('a');a.href=u;a.download='resized.jpg';a.textContent='下载';document.getElementById('out').innerHTML=c.width+'x'+c.height+' ';document.getElementById('out').appendChild(a)"),
 "image-converter": _img("var fmt=document.getElementById('f2').value;var c=document.createElement('canvas');c.width=i.width;c.height=i.height;c.getContext('2d').drawImage(i,0,0);var u=c.toDataURL(fmt);var a=document.createElement('a');a.href=u;a.download='converted.'+fmt.split('/')[1];a.textContent='下载';document.getElementById('out').innerHTML=c.width+'x'+c.height+' ';document.getElementById('out').appendChild(a)"),
 "image-rotate": _img("var c=document.createElement('canvas');c.width=i.height;c.height=i.width;var x=c.getContext('2d');x.translate(c.width/2,c.height/2);x.rotate(Math.PI/2);x.drawImage(i,-i.width/2,-i.height/2);var u=c.toDataURL('image/jpeg',.9);var a=document.createElement('a');a.href=u;a.download='rotated.jpg';a.textContent='下载';document.getElementById('out').appendChild(a)"),
 "image-grayscale": _img("var c=document.createElement('canvas');c.width=i.width;c.height=i.height;var x=c.getContext('2d');x.drawImage(i,0,0);var d=x.getImageData(0,0,c.width,c.height),p=d.data;for(var k=0;k<p.length;k+=4){var g=p[k]*.3+p[k+1]*.59+p[k+2]*.11;p[k]=p[k+1]=p[k+2]=g}var u=c.toDataURL('image/jpeg',.9)||'';x.putImageData(d,0,0);var a=document.createElement('a');a.href=c.toDataURL('image/jpeg',.9);a.download='gray.jpg';a.textContent='下载';document.getElementById('out').appendChild(a)"),
 "image-to-base64": _img("var r2=new FileReader();r2.onload=function(){var s=r2.result;document.getElementById('out').textContent=s.length>5000?s.slice(0,5000)+'...('+s.length+'字符)':s};r2.readAsDataURL(f)"),
 "image-info": _img("document.getElementById('out').textContent='尺寸: '+i.width+' x '+i.height+'  类型: '+(f.type||'')+'  大小: '+(f.size/1024).toFixed(1)+' KB'"),
 "image-compressor": _img("var q=+document.getElementById('q').value;document.getElementById('qv').textContent=q;var c=document.createElement('canvas');c.width=i.width;c.height=i.height;c.getContext('2d').drawImage(i,0,0);var u=c.toDataURL('image/jpeg',q/100);var a=document.createElement('a');a.href=u;a.download='compressed.jpg';a.textContent='下载';var kb=(f.size/1024).toFixed(1);document.getElementById('out').innerHTML='原 '+kb+' KB → 压缩后 '+(u.length*0.75/1024).toFixed(1)+' KB ';document.getElementById('out').appendChild(a)"),
}

CONTROLS_EXTRA3 = {
 "image-resizer":"<input type='file' id='f' accept='image/*'><label>目标宽度</label><input id='w' type='number' value='800' min='10' max='4000'>",
 "image-converter":"<input type='file' id='f' accept='image/*'><label>目标格式</label><select id='f2'><option value='image/jpeg'>JPEG</option><option value='image/png'>PNG</option><option value='image/webp'>WebP</option></select>",
 "image-rotate":"<input type='file' id='f' accept='image/*'>",
 "image-grayscale":"<input type='file' id='f' accept='image/*'>",
 "image-to-base64":"<input type='file' id='f' accept='image/*'>",
 "image-info":"<input type='file' id='f' accept='image/*'>",
 "image-compressor":"<input type='file' id='f' accept='image/*'><label>压缩质量</label><input id='q' type='range' min='30' max='95' value='70'><span id='qv'>70</span>",
}

ICONS_EXTRA3 = {
 "image-resizer":"📐","image-converter":"🖼️","image-rotate":"🔄","image-grayscale":"🌓","image-to-base64":"🔡","image-info":"ℹ️","image-compressor":"🗜️",
}

TOOLS_EXTRA3 = [
 dict(slug="image-resizer", cat="image", zh="图片尺寸调整", en="Image Resizer", zh_desc="在线调整图片尺寸，可以自由设置宽度/高度，纯本地处理。", en_desc="Resize images online with custom width/height, all local."),
 dict(slug="image-converter", cat="image", zh="图片格式转换", en="Image Converter", zh_desc="在线把图片在 JPEG/PNG/WebP 之间转换，高清输出。", en_desc="Convert images between JPEG, PNG, WebP online."),
 dict(slug="image-rotate", cat="image", zh="图片旋转", en="Image Rotate", zh_desc="在线旋转图片 90 度，一键导出。", en_desc="Rotate images 90 degrees online."),
 dict(slug="image-grayscale", cat="image", zh="图片灰度", en="Image Grayscale", zh_desc="在线把图片转成黑白灰度图。", en_desc="Convert images to grayscale online."),
 dict(slug="image-to-base64", cat="image", zh="图片转 Base64", en="Image to Base64", zh_desc="把图片转成 Base64 数据。", en_desc="Convert an image to Base64 data."),
 dict(slug="image-info", cat="image", zh="图片信息", en="Image Info", zh_desc="查看图片的尺寸、类型、大小。", en_desc="View image dimensions, type, and size."),
 dict(slug="image-compressor", cat="image", zh="图片压缩", en="Image Compressor", zh_desc="在线压缩图片，调整质量，减小体积，纯本地处理。", en_desc="Compress images online by quality, reduce file size locally."),
]
