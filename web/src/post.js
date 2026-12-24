// HDR pipeline: MSAA scene -> ambient occlusion -> aerial perspective + lamp light -> bloom + sun shafts -> film grade
import * as THREE from 'three';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
import { U } from './world.js';

const VS = 'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,1.,1.);}';
const DEPTH = `uniform sampler2D tD;uniform mat4 uIP;uniform vec2 uNF;
float rawD(vec2 u){return textureLod(tD,u,0.).r;}
float linD(float d){return uNF.x*uNF.y/(uNF.y-d*(uNF.y-uNF.x));}
vec3 vpos(vec2 u,float d){vec4 p=uIP*vec4(vec3(u,d)*2.-1.,1.);return p.xyz/p.w;}
`;
const mat = (fs, uniforms, o = {}) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: fs, uniforms, depthTest: false, depthWrite: false, toneMapped: false, ...o });
const MAXL = 14;

export class Post {
  constructor(renderer, q) {
    this.r = renderer; this.q = q; const H = THREE.HalfFloatType, o = { type: H, depthBuffer: false };
    this.scene = new THREE.WebGLRenderTarget(4, 4, { type: H, samples: q.msaa, depthTexture: new THREE.DepthTexture(4, 4, THREE.UnsignedIntType) });
    this.ao = new THREE.WebGLRenderTarget(4, 4, { type: THREE.UnsignedByteType, depthBuffer: false }); this.ao2 = this.ao.clone();
    this.lit = new THREE.WebGLRenderTarget(4, 4, o); this.shaft = new THREE.WebGLRenderTarget(4, 4, o);
    this.mips = Array.from({ length: 6 }, () => new THREE.WebGLRenderTarget(4, 4, o));
    const d = { tD: { value: this.scene.depthTexture }, uIP: { value: new THREE.Matrix4() }, uNF: { value: new THREE.Vector2() } }; this.d = d;
    this.fog = { uFogCol: { value: new THREE.Color() }, uFogSun: { value: new THREE.Color() }, uFogD: { value: .00020 }, uIV: { value: new THREE.Matrix4() }, uCam: { value: new THREE.Vector3() }, uSun: U.uSun, uNight: U.uNight };
    this.lamps = Array.from({ length: MAXL }, () => new THREE.Vector4(0, -999, 0, 0)); this.head = { value: new THREE.Vector4() }; this.headDir = { value: new THREE.Vector3(0, 0, -1) };
    this.mAO = mat(DEPTH + `varying vec2 vUv;uniform mat4 uP;uniform vec2 uPx;
void main(){float d=rawD(vUv);if(d>=.99999){gl_FragColor=vec4(1.);return;}vec3 p=vpos(vUv,d);if(-p.z>190.){gl_FragColor=vec4(1.);return;}
vec2 x=vec2(uPx.x,0.),y=vec2(0.,uPx.y);vec3 r=vpos(vUv+x,rawD(vUv+x))-p,l=p-vpos(vUv-x,rawD(vUv-x)),t=vpos(vUv+y,rawD(vUv+y))-p,b=p-vpos(vUv-y,rawD(vUv-y));
vec3 n=normalize(cross(abs(r.z)<abs(l.z)?r:l,abs(t.z)<abs(b.z)?t:b));
float ign=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))));float R=1.7,rs=min(.5*R*uP[1][1]/-p.z,.32);float s=0.;vec2 asp=vec2(uP[0][0]/uP[1][1],1.);
for(int i=0;i<AOS;i++){float a=(float(i)+ign)/float(AOS);float th=a*float(AOS)*2.39996+ign*6.2832;vec2 u=vUv+vec2(cos(th),sin(th))*asp*rs*(a*a*.96+.04);vec3 v=vpos(u,rawD(u))-p;float vv=dot(v,v),vn=dot(v,n);float f=max(0.,1.-vv/(R*R));s+=f*f*max(0.,(vn-.015-.0016*-p.z)/(sqrt(vv)+.02));}
float ao=clamp(1.-s*3.1/float(AOS),0.,1.);gl_FragColor=vec4(mix(ao,1.,smoothstep(120.,190.,-p.z)));}`, { ...d, uP: { value: new THREE.Matrix4() }, uPx: { value: new THREE.Vector2() } }, { defines: { AOS: q.ao } });
    this.mBlur = mat(DEPTH + `varying vec2 vUv;uniform sampler2D tA;uniform vec2 uDir;void main(){float z=linD(rawD(vUv)),s=0.,w=0.;for(int i=-3;i<=3;i++){vec2 u=vUv+uDir*float(i);float k=exp(-float(i*i)*.12)*exp(-abs(linD(rawD(u))-z)*18./(1.+z*.35));s+=textureLod(tA,u,0.).r*k;w+=k;}gl_FragColor=vec4(s/w);}`, { ...d, tA: { value: null }, uDir: { value: new THREE.Vector2() } });
    this.mLit = mat(DEPTH + `varying vec2 vUv;uniform sampler2D tC,tA;uniform vec3 uFogCol,uFogSun,uCam,uSun,uHeadDir;uniform float uFogD,uNight;uniform mat4 uIV;uniform vec4 uL[${MAXL}],uHead;
void main(){vec3 c=min(textureLod(tC,vUv,0.).rgb,vec3(60.));float d=rawD(vUv);vec3 vp=vpos(vUv,min(d,.999999));vec3 wp=(uIV*vec4(vp,1.)).xyz;vec3 dir=normalize(wp-uCam);
if(d<.99999){float dist=length(vp);
#if AO
float ao=textureLod(tA,vUv,0.).r;float lum=dot(c,vec3(.3,.6,.1));ao=mix(ao,1.,smoothstep(.15,1.3,lum)*.45);c*=mix(vec3(ao),vec3(1.),vec3(.06,.03,0.)*(1.-ao));
#endif
if(uNight>.02){vec3 E=vec3(0.);for(int i=0;i<${MAXL};i++){vec3 v=uL[i].xyz-wp;float r2=dot(v,v);float cone=smoothstep(.12,.75,v.y/sqrt(r2+.01));E+=vec3(1.,.68,.36)*uL[i].w*cone/(1.+r2*.045)*smoothstep(900.,200.,r2);}
vec3 hv=wp-uHead.xyz;float hr=length(hv)+.01;float hc=smoothstep(.90,.985,dot(hv/hr,uHeadDir));E+=vec3(1.,.93,.78)*uHead.w*hc/(1.+hr*hr*.02);c+=c*E*uNight;}
float h=max(0.,wp.y-12.),fd=dist*uFogD*(1.+1.2*uNight)*mix(1.,.45,smoothstep(0.,60.,h));float f=1.-exp(-fd-fd*fd*.7);float s=max(dot(dir,uSun),0.);vec3 fc=uFogCol+uFogSun*(pow(s,8.)*.55+pow(s,2.)*.18);c=mix(c,fc,f);}
else if(uNight>.02){float h=max(dir.y,0.);c+=uNight*mix(vec3(.030,.036,.055),vec3(.006,.010,.024),pow(h,.45));vec3 q=dir*170.;vec3 id=floor(q);float rn=fract(sin(dot(id,vec3(12.98,78.23,37.72)))*43758.5);float st=step(.9965,rn)*smoothstep(.42,.05,length(fract(q)-.5));c+=uNight*st*vec3(.8,.88,1.)*(.25+.9*fract(rn*913.))*smoothstep(.03,.3,h);}
gl_FragColor=vec4(c,1.);}`, { ...d, ...this.fog, tC: { value: this.scene.texture }, tA: { value: this.ao.texture }, uL: { value: this.lamps }, uHead: this.head, uHeadDir: this.headDir }, { defines: { AO: q.ao ? 1 : 0 } });
    this.mDown = mat(`varying vec2 vUv;uniform sampler2D tC;uniform vec2 uPx;uniform float uFirst;vec3 s(vec2 o){vec3 c=textureLod(tC,vUv+o*uPx,0.).rgb;if(uFirst>.5){float l=max(c.r,max(c.g,c.b));c*=smoothstep(.9,2.6,l)*min(1.,14./max(l,.01));}return c;}
void main(){gl_FragColor=vec4(s(vec2(0.))*.25+(s(vec2(1.,1.))+s(vec2(-1.,1.))+s(vec2(1.,-1.))+s(vec2(-1.,-1.)))*.125+(s(vec2(2.,0.))+s(vec2(-2.,0.))+s(vec2(0.,2.))+s(vec2(0.,-2.)))*.0625,1.);}`, { tC: { value: null }, uPx: { value: new THREE.Vector2() }, uFirst: { value: 0 } });
    this.mUp = mat(`varying vec2 vUv;uniform sampler2D tC;uniform vec2 uPx;void main(){vec3 c=textureLod(tC,vUv,0.).rgb*.25;for(int i=0;i<4;i++){vec2 o=vec2(i<2?1.:-1.,i%2==0?1.:-1.);c+=textureLod(tC,vUv+o*uPx,0.).rgb*.1875;}gl_FragColor=vec4(c*.82,1.);}`, { tC: { value: null }, uPx: { value: new THREE.Vector2() } }, { blending: THREE.AdditiveBlending, transparent: true });
    this.mShaft = mat(`varying vec2 vUv;uniform sampler2D tD,tC;uniform vec2 uS;uniform float uAsp;void main(){vec2 dl=(uS-vUv)*.72/26.;float j=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))));vec2 u=vUv+dl*j;float w=1.;vec3 a=vec3(0.);for(int i=0;i<26;i++){vec2 q=(u-uS)*vec2(uAsp,1.);float sky=step(.99999,textureLod(tD,u,0.).r)*step(abs(u.x-.5),.5)*step(abs(u.y-.5),.5);a+=min(textureLod(tC,u,0.).rgb,vec3(3.))*sky*w*exp(-dot(q,q)*7.);w*=.955;u+=dl;}gl_FragColor=vec4(a/26.,1.);}`, { tD: d.tD, tC: { value: this.scene.texture }, uS: { value: new THREE.Vector2() }, uAsp: { value: 1 } });
    this.mOut = new THREE.ShaderMaterial({ vertexShader: VS, depthTest: false, depthWrite: false, uniforms: { tC: { value: this.lit.texture }, tB: { value: this.mips[0].texture }, tS: { value: this.shaft.texture }, uSh: { value: 0 }, uShC: { value: new THREE.Color() }, uT: U.uTime, uPx: { value: new THREE.Vector2() }, uNight: U.uNight }, fragmentShader: `varying vec2 vUv;uniform sampler2D tC,tB,tS;uniform float uSh,uT,uNight;uniform vec3 uShC;uniform vec2 uPx;
void main(){vec3 c=textureLod(tC,vUv,0.).rgb;vec3 bl=(textureLod(tC,vUv+vec2(uPx.x,0.),0.).rgb+textureLod(tC,vUv-vec2(uPx.x,0.),0.).rgb+textureLod(tC,vUv+vec2(0.,uPx.y),0.).rgb+textureLod(tC,vUv-vec2(0.,uPx.y),0.).rgb)*.25;vec3 dt=c-bl;c=max(c+clamp(dt*.35,-c*.18,c*.18),vec3(0.));
c+=textureLod(tB,vUv,0.).rgb*mix(.022,.10,uNight)+textureLod(tS,vUv,0.).rgb*uShC*uSh;
gl_FragColor=vec4(c,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
vec3 g=gl_FragColor.rgb;float l=dot(g,vec3(.299,.587,.114));g=mix(g,g*g*(3.-2.*g),.42);g=mix(vec3(l),g,1.07);g+=mix(vec3(-.006,.0,.012),vec3(.014,.005,-.014),smoothstep(.1,.8,l))*(1.-uNight*.7);vec2 v=vUv-.5;g*=1.-dot(v,v)*.32;
float n=fract(sin(dot(gl_FragCoord.xy+fract(uT)*61.,vec2(12.9898,78.233)))*43758.5453)-.5;g+=n*.014;gl_FragColor=vec4(g,1.);}` });
    this.fq = new FullScreenQuad(); this._v = new THREE.Vector3(); this._s = new THREE.Vector2();
  }
  setSize(w, h) {
    const f = n => Math.max(2, Math.floor(n)); this.w = w; this.h = h; this.scene.setSize(w, h); this.lit.setSize(w, h); this.ao.setSize(f(w / 2), f(h / 2)); this.ao2.setSize(f(w / 2), f(h / 2)); this.shaft.setSize(f(w / 4), f(h / 4));
    this.mips.forEach((m, i) => m.setSize(f(w / 2 ** (i + 1)), f(h / 2 ** (i + 1))));
  }
  _pass(m, t) { this.fq.material = m; this.r.setRenderTarget(t); const a = this.r.autoClear; this.r.autoClear = false; this.fq.render(this.r); this.r.autoClear = a; }
  setLamps(list, cam) { // nearest street lamps
    const a = list.map(p => [p.distanceToSquared(cam), p]).filter(e => e[0] < 16000).sort((x, y) => x[0] - y[0]); this.lamps.forEach((l, i) => { if (a[i]) l.set(a[i][1].x, a[i][1].y, a[i][1].z, 17); else l.set(0, -999, 0, 0); });
  }
  render(scene, camera) {
    const r = this.r, d = this.d; r.setRenderTarget(this.scene); r.render(scene, camera);
    d.uIP.value.copy(camera.projectionMatrixInverse); d.uNF.value.set(camera.near, camera.far); this.fog.uIV.value.copy(camera.matrixWorld); this.fog.uCam.value.setFromMatrixPosition(camera.matrixWorld);
    if (this.q.ao) { const px = [2 / this.w, 2 / this.h]; this.mAO.uniforms.uP.value.copy(camera.projectionMatrix); this.mAO.uniforms.uPx.value.set(1 / this.w, 1 / this.h); this._pass(this.mAO, this.ao); const b = this.mBlur.uniforms; b.tA.value = this.ao.texture; b.uDir.value.set(px[0], 0); this._pass(this.mBlur, this.ao2); b.tA.value = this.ao2.texture; b.uDir.value.set(0, px[1]); this._pass(this.mBlur, this.ao); }
    this._pass(this.mLit, this.lit);
    const M = this.mips, D = this.mDown.uniforms, Up = this.mUp.uniforms; for (let i = 0; i < M.length; i++) { const s = i ? M[i - 1] : this.lit; D.tC.value = s.texture; D.uPx.value.set(1 / s.width, 1 / s.height); D.uFirst.value = i ? 0 : 1; this._pass(this.mDown, M[i]); }
    for (let i = M.length - 1; i > 0; i--) { Up.tC.value = M[i].texture; Up.uPx.value.set(1 / M[i].width, 1 / M[i].height); this._pass(this.mUp, M[i - 1]); }
    const s = this._v.copy(U.uSun.value).multiplyScalar(1000).add(this.fog.uCam.value).project(camera), fw = camera.getWorldDirection(new THREE.Vector3()).dot(U.uSun.value), O = this.mOut.uniforms; let k = fw > 0 ? THREE.MathUtils.smoothstep(fw, .25, .75) * THREE.MathUtils.smoothstep(U.uSun.value.y, -.02, .06) : 0; O.uSh.value = k * .5; O.uShC.value.copy(this.fog.uFogSun.value).multiplyScalar(.3);
    if (k > .01) { this.mShaft.uniforms.uS.value.set(s.x * .5 + .5, s.y * .5 + .5); this.mShaft.uniforms.uAsp.value = camera.aspect; this._pass(this.mShaft, this.shaft); }
    O.uPx.value.set(1 / this.w, 1 / this.h); this._pass(this.mOut, null);
  }
}
