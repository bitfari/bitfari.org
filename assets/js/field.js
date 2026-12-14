/* Screen-grid fields. The hero "arrives": the camera glides forward over a night city
   of screens. The closing section "leaves": the same city seen from a rising camera
   that drifts backward, with broadcasts rippling out as it recedes toward the horizon. */
(function(){
  var FS=[
  'precision highp float;',
  'uniform vec2 uRes;uniform float uTime;uniform vec2 uMouse;',
  'uniform float uSpeed;uniform float uPitch;uniform float uHeight;uniform float uRise;uniform float uLight;',
  'float hash(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}',
  'const float P=7.0;',
  'void main(){',
  '  vec2 uv=(gl_FragCoord.xy-0.5*uRes)/uRes.y;',
  '  float rise=uRise*(0.5+0.5*sin(uTime*0.12));',
  '  vec3 ro=vec3(uMouse.x*0.7,uHeight+rise+uMouse.y*0.12,uTime*uSpeed);',
  '  float pitch=uPitch-rise*0.08+uMouse.y*0.04;',
  '  vec3 fw=normalize(vec3(uMouse.x*0.05,sin(pitch),cos(pitch)));',
  '  vec3 rt=normalize(cross(vec3(0.,1.,0.),fw));',
  '  vec3 up=cross(fw,rt);',
  '  vec3 rd=normalize(fw*1.25+uv.x*rt+uv.y*up);',
  '  vec3 col=mix(vec3(0.027,0.063,0.098),vec3(0.965,0.976,0.984),uLight);',
  '  if(rd.y<-0.002){',
  '    float t=-ro.y/rd.y;',
  '    vec3 p=ro+rd*t;',
  '    vec2 g=p.xz*2.0;',
  '    vec2 id=floor(g);vec2 f=fract(g)-0.5;',
  '    float h=hash(id);',
  '    float on=step(0.38,h);',
  '    float pulse=0.0;',
  '    for(int i=0;i<3;i++){',
  '      float fi=float(i);',
  '      float lt=uTime+fi*(P/3.0);',
  '      float cyc=floor(lt/P);',
  '      float ph=fract(lt/P);',
  '      float camZ=(cyc*P-fi*(P/3.0))*uSpeed*2.0;',
  '      vec2 o=vec2((hash(vec2(cyc,fi+1.7))-0.5)*14.0,camZ+7.0+hash(vec2(fi+3.1,cyc))*12.0);',
  '      float d=length(id+0.5-o);',
  '      float r=ph*20.0;',
  '      pulse+=exp(-pow((d-r)*0.9,2.0))*(1.0-ph)*(1.0-ph);',
  '      pulse+=exp(-d*d*0.6)*smoothstep(0.25,0.0,ph)*1.5;',
  '    }',
  '    float tw=pow(0.5+0.5*sin(uTime*(0.4+h*1.8)+h*60.0),8.0);',
  '    float b=on*(0.16+0.9*tw*step(0.82,h)+1.8*pulse);',
  '    float aa=0.015+t*0.02;',
  '    float sq=max(abs(f.x),abs(f.y*1.35));',
  '    float cell=1.0-smoothstep(0.16-aa,0.16+aa,sq);',
  '    float glow=exp(-sq*sq*14.0)*0.45;',
  '    vec3 cyan=mix(vec3(0.165,0.824,0.929),vec3(0.02,0.62,0.78),uLight);vec3 pin=mix(vec3(0.2,0.624,1.0),vec3(0.09,0.41,0.79),uLight);',
  '    vec3 c=mix(cyan,pin,step(0.93,h));',
  '    c=mix(c,mix(vec3(1.0),vec3(0.02,0.2,0.32),uLight),clamp(pulse*0.45,0.0,0.65));',
  '    float fog=exp(-t*0.085);',
  '    float ink=(cell+glow)*b*fog;',
  '    col=mix(col+c*ink,mix(col,c,clamp(ink*1.15,0.0,1.0)),uLight);',
  '    float edge=0.5-max(abs(f.x),abs(f.y));',
  '    float line=1.0-smoothstep(0.0,aa*1.2+0.008,edge);',
  '    float lm=line*fog*smoothstep(28.0,4.0,t);',
  '    col=mix(col+vec3(0.08,0.32,0.42)*lm*0.16,mix(col,vec3(0.6,0.76,0.84),lm*0.12),uLight);',
  '  }',
  '  float hz=exp(-abs(rd.y+0.01)*18.0);',
  '  col=mix(col+vec3(0.05,0.3,0.4)*hz*0.55,mix(col,vec3(0.72,0.9,0.96),hz*0.6),uLight);',
  '  col+=(hash(gl_FragCoord.xy+uTime)-0.5)/255.0;',
  '  gl_FragColor=vec4(col,1.0);',
  '}'].join('\n');
  var VS='attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';

  var MODES={
    arrive:{speed:0.35, pitch:-0.20, height:1.35, rise:0.0, t0:4.0},
    leave: {speed:-0.28, pitch:-0.10, height:1.9, rise:0.6, t0:21.0}
  };

  var reduce=window.matchMedia('(prefers-reduced-motion: reduce)');
  var dpr=Math.min(window.devicePixelRatio||1,1.5);
  var tx=0,ty=0;
  window.addEventListener('pointermove',function(e){
    tx=(e.clientX/window.innerWidth)*2-1;
    ty=-((e.clientY/window.innerHeight)*2-1);
  },{passive:true});

  function init(canvas){
    var m=MODES[canvas.dataset.mode]||MODES.arrive;
    var host=canvas.closest('.fx-host');
    var gl=canvas.getContext('webgl',{antialias:false,alpha:false,powerPreference:'high-performance'});
    function bail(){canvas.parentNode.style.display='none';}
    if(!gl) return bail();
    function sh(type,src){var o=gl.createShader(type);gl.shaderSource(o,src);gl.compileShader(o);
      if(!gl.getShaderParameter(o,gl.COMPILE_STATUS)){console.warn(gl.getShaderInfoLog(o));return null;}return o;}
    var v=sh(gl.VERTEX_SHADER,VS),f=sh(gl.FRAGMENT_SHADER,FS);
    if(!v||!f) return bail();
    var prog=gl.createProgram();gl.attachShader(prog,v);gl.attachShader(prog,f);gl.linkProgram(prog);
    if(!gl.getProgramParameter(prog,gl.LINK_STATUS)) return bail();
    gl.useProgram(prog);
    var buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf);
    gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
    var loc=gl.getAttribLocation(prog,'p');gl.enableVertexAttribArray(loc);gl.vertexAttribPointer(loc,2,gl.FLOAT,false,0,0);
    var U={};['uRes','uTime','uMouse','uSpeed','uPitch','uHeight','uRise','uLight'].forEach(function(n){U[n]=gl.getUniformLocation(prog,n);});
    gl.uniform1f(U.uSpeed,m.speed);gl.uniform1f(U.uPitch,m.pitch);gl.uniform1f(U.uHeight,m.height);gl.uniform1f(U.uRise,m.rise);

    function applyTheme(){gl.uniform1f(U.uLight,document.documentElement.getAttribute('data-theme')==='light'?1:0);}
    applyTheme();
    var mx=0,my=0,running=false,visible=false,raf=0,first=true,start=performance.now();
    function draw(t,still){
      if(still){mx=my=0;}else{mx+=(tx-mx)*0.04;my+=(ty-my)*0.04;}
      gl.uniform1f(U.uTime,t);gl.uniform2f(U.uMouse,mx,my);
      gl.drawArrays(gl.TRIANGLES,0,3);
      if(first){first=false;canvas.classList.add('ready');}
    }
    function resize(){
      var r=host.getBoundingClientRect();
      var scale=r.width<700?Math.min(dpr,1.25):dpr;
      canvas.width=Math.max(1,Math.round(r.width*scale));
      canvas.height=Math.max(1,Math.round(r.height*scale));
      gl.viewport(0,0,canvas.width,canvas.height);
      gl.uniform2f(U.uRes,canvas.width,canvas.height);
      if(!running) draw(m.t0+5.0,true);
    }
    function loop(now){if(!running)return;draw((now-start)/1000+m.t0,false);raf=requestAnimationFrame(loop);}
    function update(){
      var should=visible&&!reduce.matches&&!document.hidden;
      if(should&&!running){running=true;raf=requestAnimationFrame(loop);}
      else if(!should&&running){running=false;cancelAnimationFrame(raf);}
      if(!should&&reduce.matches) draw(m.t0+5.0,true);
    }
    new IntersectionObserver(function(es){visible=es[0].isIntersecting;update();},{rootMargin:'100px'}).observe(host);
    document.addEventListener('visibilitychange',update);
    document.addEventListener('themechange',function(){applyTheme();if(!running)draw(m.t0+5.0,true);});
    if(reduce.addEventListener) reduce.addEventListener('change',update);
    if(window.ResizeObserver) new ResizeObserver(resize).observe(host); else window.addEventListener('resize',resize);
    canvas.addEventListener('webglcontextlost',function(e){e.preventDefault();running=false;bail();});
    resize();update();
  }
  document.querySelectorAll('canvas.field').forEach(init);
})();
