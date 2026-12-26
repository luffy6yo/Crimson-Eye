"""Crimson Eye.  Установка: pip install pygame moderngl
Мышь - взгляд, клик - моргнуть, окно тянется за края,
1/2/3 - размер 16:9 / 4:3 / 1:1, F11 - полный экран, Esc - выход."""
import math, random, time
import moderngl
import pygame

W, H = 1920, 1080  # внутренняя сетка пикселей
SIZES = {pygame.K_1: (1280, 720), pygame.K_2: (960, 720), pygame.K_3: (720, 720)}

VERT = """#version 330
in vec2 a; out vec2 uv;
void main(){ uv = a * .5 + .5; gl_Position = vec4(a, 0, 1); }"""

EYE = """#version 330
out vec4 frag;
uniform vec2 look;uniform float t,open,asp;
float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
vec3 eye(vec2 p){
 float u=p.x,v=p.y,k=max(0.,1.-u*u);
 float top=mix(.04,-.5*pow(k,.8),open),bot=mix(.06,.41*pow(k,.9),open);
 float tex=ns(p*38.);
 vec3 col=vec3(.035,.012,.012);
 float skin=smoothstep(1.,.45,length(vec2(u/1.25,(v+.04)/.78)));
 col=mix(col,vec3(.75,.05,.03)*(.55+.7*ns(p*vec2(14.,26.))),skin);
 col*=1.-.7*smoothstep(.03,0.,abs(v+.68*k+.03))*step(abs(u),.92);
 if(abs(u)<1.&&v>top&&v<bot){
  vec2 d=p-look;float r=length(d),a=atan(d.y,d.x);
  col=mix(vec3(1.,.5,.3),vec3(.7,.04,.02),u*u)*(.75+.35*tex);
  float vein=abs(ns(p*vec2(7.,13.)+ns(p*9.)*2.)-.5);
  col=mix(col,vec3(.55,0,0),smoothstep(.05,0.,vein)*smoothstep(.45,.6,r));
  if(r<.43){
   float ray=ns(vec2(a*22.,r*7.))*.7+ns(vec2(a*60.,r*15.))*.3;
   col=vec3(1.,.04+.3*ray*ray,.02)*(.65+.55*ray);
   col*=1.-.6*smoothstep(.36,.43,r);
   col=mix(vec3(.04,0,0),col,smoothstep(.17,.195,r+.006*sin(t*1.3)));
   col=mix(vec3(.85,.09,.05)*(.6+.6*tex),col,smoothstep(.085,.105,r));
  }
  vec2 q=abs(d-vec2(-.15,-.13));
  col=mix(col,vec3(1.,.9,.65),step(max(q.x,q.y),.033));
  col*=.4+.6*smoothstep(0.,.13,v-top);
 }
 float e=min(abs(v-top),abs(v-bot)),in1=step(abs(u),1.04);
 col=mix(col,vec3(.05,0,0),smoothstep(.045,.015,e)*in1);
 float lash=step(.55,ns(vec2(u*55.+(v-top)*30.,1.)));
 col=mix(col,vec3(.04,0,0),lash*in1*step(v,top)*smoothstep(.13,0.,top-v));
 return col;
}
void main(){
 vec2 px=vec2(gl_FragCoord.x,1080.-gl_FragCoord.y);
 vec2 s=px/vec2(1920,1080)-.5;
 s*=1.+.09*dot(s,s);
 float line=floor(px.y/4.),f=floor(t*24.);
 float tear=step(.985,h(vec2(floor(px.y/40.),floor(t*9.))));
 s.x+=(h(vec2(line,f))-.5)*.002+tear*.018*sin(t*40.);
 vec2 p=s*vec2(max(asp*1.,1.2),max(1.2/asp,1.))*2.;
 p=(floor(p*190.)+.5)/190.;
 vec2 ab=vec2(.008,0);
 vec3 col=vec3(eye(p-ab).r,eye(p).g,eye(p+ab).b);
 col+=col*col*.25;
 col*=.62+.38*step(1.,mod(px.y,4.));
 col*=.82+.18*step(1.,mod(px.x,3.));
 col*=.95+.05*sin(t*110.)+.12*smoothstep(.08,0.,abs(fract(px.y/1080.-t*.13)-.5));
 col+=(h(px+f)-.5)*.13;
 col+=step(.9993,h(floor(px/3.)+f))*.5;
 col+=vec3(.03,.012,.012)+.05*smoothstep(.5,0.,length(s-vec2(.22,-.25)));
 col*=smoothstep(.85,.3,length(s));
 if(abs(s.x)>.5||abs(s.y)>.5)col=vec3(0);
 frag=vec4(col,1);
}"""

# второй проход: растягиваем кадр на окно и кладем сверху HUD
SHOW = """#version 330
uniform sampler2D scene, hud; in vec2 uv; out vec4 frag;
void main(){
    vec4 h = texture(hud, uv);
    frag = vec4(mix(texture(scene, uv).rgb, h.rgb, h.a), 1);
}"""


def draw_hud(surf, font, fps, auto, blink_rec):
    surf.fill((0, 0, 0, 0))

    def text(s, x, y, right=False):
        img = font.render(s, True, (255, 74, 58))
        surf.blit(img, (x - img.get_width() if right else x, y))

    text("VOID  01  CRIMSON EYE", 40, 30)
    text("RAW EYE", 40, 62)
    text(f"{fps:.0f} FPS  {W}x{H}", W - 40, 30, True)
    text("AUTOPILOT" if auto else "TRACKING", W - 40, 62, True)
    if blink_rec:
        pygame.draw.circle(surf, (255, 40, 30), (52, 152), 11)
    text("REC  CAM 01", 74, 136)
    text("MODE CHROMA   PALETTE BONE   SENS 1.00   F1 HELP", 40, H - 70)
    text(time.strftime("%d.%m.%Y  %H:%M:%S"), W - 40, H - 70, True)


def main():
    pygame.init()
    pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MAJOR_VERSION, 3)
    pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MINOR_VERSION, 3)
    pygame.display.gl_set_attribute(pygame.GL_CONTEXT_PROFILE_MASK, pygame.GL_CONTEXT_PROFILE_CORE)
    flags = pygame.OPENGL | pygame.DOUBLEBUF | pygame.RESIZABLE
    pygame.display.set_mode((1280, 720), flags)
    pygame.display.set_caption("Crimson Eye")

    ctx = moderngl.create_context()
    quad = ctx.buffer(data=bytes(memoryview(__import__("array").array("f", [-1, -1, 3, -1, -1, 3]))))
    eye = ctx.program(vertex_shader=VERT.replace("out vec2 uv;", "").replace("uv = a * .5 + .5; ", ""),
                      fragment_shader=EYE)
    show = ctx.program(vertex_shader=VERT, fragment_shader=SHOW)
    eye_vao = ctx.vertex_array(eye, [(quad, "2f", "a")])
    show_vao = ctx.vertex_array(show, [(quad, "2f", "a")])

    scene = ctx.texture((W, H), 4)
    fbo = ctx.framebuffer(color_attachments=[scene])
    hud_tex = ctx.texture((W, H), 4)
    hud = pygame.Surface((W, H), pygame.SRCALPHA)
    font = pygame.font.SysFont("consolas,dejavusansmono,couriernew", 28, bold=True)
    show["scene"].value = 0
    show["hud"].value = 1

    clock = pygame.time.Clock()
    x = y = tx = ty = 0.0
    last_move, blink_at, next_blink, hud_at = -10.0, -10.0, 3.0, 0.0
    running = True
    while running:
        now = time.perf_counter() % 100000
        t = pygame.time.get_ticks() / 1000
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                running = False
            elif e.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
                w, h = pygame.display.get_window_size()
                tx = max(-1, min(1, e.pos[0] / w * 2 - 1))
                ty = max(-1, min(1, e.pos[1] / h * 2 - 1))
                last_move = t
                if e.type == pygame.MOUSEBUTTONDOWN:
                    blink_at = t
            elif e.type == pygame.KEYDOWN and e.key in SIZES:
                pygame.display.set_mode(SIZES[e.key], flags)
            elif e.type == pygame.KEYDOWN and e.key == pygame.K_F11:
                pygame.display.toggle_fullscreen()

        auto = t - last_move > 4
        if auto:
            tx, ty = math.sin(t / 1.3) * .6, math.sin(t / .9) * .4
        k = 1 - .88 ** (clock.get_time() / 16.7)  # плавность не зависит от FPS
        x += (tx - x) * k
        y += (ty - y) * k
        if t > next_blink:
            blink_at, next_blink = t, t + random.uniform(2.5, 6)
        b = (t - blink_at) / .22
        opened = 1 - math.sin(b * math.pi) if 0 < b < 1 else 1.0

        if now - hud_at > .5 or now < hud_at:
            hud_at = now
            draw_hud(hud, font, clock.get_fps(), auto, int(t * 2) % 2 == 0)
            hud_tex.write(pygame.image.tobytes(hud, "RGBA", True))

        w, h = pygame.display.get_window_size()
        eye["look"].value = (x * .3, y * .12)
        eye["t"].value = t % 600
        eye["open"].value = opened
        eye["asp"].value = w / max(h, 1)
        fbo.use()
        eye_vao.render()

        ctx.screen.use()
        ctx.viewport = (0, 0, w, h)
        scene.use(0)
        hud_tex.use(1)
        show_vao.render()
        pygame.display.flip()
        clock.tick(60)
    pygame.quit()


if __name__ == "__main__":
    main()
