(function(){var X=window.__grpx,g=window.__grp;function roofY(x,z){var y=0;for(var i=0;i<X.boxes.length;i++){var b=X.boxes[i];if(x>b.minX&&x<b.maxX&&z>b.minZ&&z<b.maxZ)y=Math.max(y,b.maxY);}return y;}
function L(){try{var B=X.BEACON,c=g.camera.position,P=g.P;if(B.on&&B.m){var dx=B.x-c.x,dz=B.z-c.z,d=Math.hypot(dx,dz),v=Math.hypot(P.vx,P.vz);
if(v>0.35){var ux=P.vx/v,uz=P.vz/v,along=dx*ux+dz*uz;
 if(d>40){var T=Math.min(170,d/v),tx=c.x+P.vx*T,tz=c.z+P.vz*T;B.x+=(tx-B.x)*0.04;B.z+=(tz-B.z)*0.04;}
 else if(along>2){var px=c.x+ux*along,pz=c.z+uz*along;B.x+=(px-B.x)*0.12;B.z+=(pz-B.z)*0.12;}
 if(d>40){B.y0=roofY(B.x,B.z);} B.m.position.set(B.x,B.y0,B.z);}}}catch(e){}requestAnimationFrame(L);}L();})();
