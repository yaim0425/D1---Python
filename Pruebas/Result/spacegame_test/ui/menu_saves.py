"""
ui/menu_saves.py - Solo sub-menu, New Game form, Load Game list.
Stars background shared via MenuBase.
"""
from __future__ import annotations
import os, random, pygame
from localization import t
from ui.widgets import Button, TextInput
from constants import SAVE_DIR, FONT_NAME

def _font(size):
    try:    return pygame.font.SysFont(FONT_NAME, size)
    except: return pygame.font.Font(None, size)

def _vivid(rng):
    from ui.menu_main import _vivid as vv
    return vv(rng)

class _Star:
    def __init__(self, w, h, rng):
        self.w=w;self.h=h;self.x=rng.uniform(0,w);self.y=rng.uniform(0,h)
        self.spd=rng.uniform(1.0,3.0);self.sz=rng.randint(1,2)
        self.col=_vivid(rng)
    def update(self): self.x+=self.spd;self.y+=self.spd
    def draw(self,s):
        if self.x>self.w:self.x-=self.w
        if self.y>self.h:self.y-=self.h
        pygame.draw.circle(s,self.col,(int(self.x),int(self.y)),self.sz)

class MenuBase:
    def __init__(self, game):
        self.game=game
        rng=random.Random()
        w,h=game.screen_width,game.screen_height
        self.stars=[_Star(w,h,rng) for _ in range(80)]
    def _draw_bg(self, surface):
        surface.fill(self.game.settings.color("background"))
        for s in self.stars: s.update(); s.draw(surface)


class SoloSubmenu(MenuBase):
    def __init__(self, game):
        super().__init__(game)
        self._f  = _font(22); self._fs = _font(14)
        cx=game.screen_width//2; bw,bh=240,44; bx=cx-bw//2
        h=game.screen_height
        self.buttons=[
            Button(pygame.Rect(bx,h//2-50,bw,bh),t("menu_new_game"),
                   font=self._f,on_click=self._new,color_bg=(35,35,55),color_hover=(75,75,135)),
            Button(pygame.Rect(bx,h//2+20,bw,bh),t("menu_load_game"),
                   font=self._f,on_click=self._load,color_bg=(35,35,55),color_hover=(75,75,135)),
            Button(pygame.Rect(bx,h//2+90,bw,bh),t("menu_back"),
                   font=self._f,on_click=self._back,color_bg=(35,35,55),color_hover=(75,75,135)),
        ]
    def _new(self):
        from game_state import State
        self.game.active_menu=NewGameMenu(self.game); self.game.push_state(State.NEW_GAME)
    def _load(self):
        from game_state import State
        self.game.active_menu=LoadGameMenu(self.game); self.game.push_state(State.LOAD_GAME)
    def _back(self):
        from game_state import State
        from ui.menu_main import MainMenu
        self.game.active_menu=MainMenu(self.game); self.game.state=State.MAIN_MENU
    def handle_event(self, event):
        for b in self.buttons: b.handle_event(event)
    def update(self): pass
    def draw(self, surface):
        self._draw_bg(surface)
        g=self.game; w,h=g.screen_width,g.screen_height
        ts=self._f.render(t("menu_play_solo"),True,(200,200,200))
        surface.blit(ts,(w//2-ts.get_width()//2,h//5))
        for b in self.buttons: b.draw(surface)


DIFFS=["very_easy","easy","medium","hard","very_hard"]
DKEYS=["diff_very_easy","diff_easy","diff_medium","diff_hard","diff_very_hard"]

class NewGameMenu(MenuBase):
    def __init__(self, game):
        super().__init__(game)
        self._f=_font(22); self._fs=_font(13)
        w,h=game.screen_width,game.screen_height
        fx=w//2-200

        self.name_input=TextInput(pygame.Rect(fx+180,h//3,220,28),self._fs,
                                   placeholder="Explorer",initial="Explorer")
        self.seed_val=random.randint(1,999999)
        self.diff_idx=2  # medium

        self.btn_seed=Button(pygame.Rect(fx+180,h//3+44,130,26),t("new_random_seed"),
                             font=self._fs,on_click=self._new_seed,
                             color_bg=(35,50,75),color_hover=(65,90,140))
        self.btn_dl=Button(pygame.Rect(fx+180,h//3+86,26,26),"<",font=self._fs,
                           on_click=self._pd,color_bg=(35,50,75),color_hover=(65,90,140))
        self.btn_dr=Button(pygame.Rect(fx+370,h//3+86,26,26),">",font=self._fs,
                           on_click=self._nd,color_bg=(35,50,75),color_hover=(65,90,140))
        self.btn_start=Button(pygame.Rect(w//2-110,h*2//3,220,44),t("new_start"),
                              font=self._f,on_click=self._start,
                              color_bg=(30,70,30),color_hover=(50,130,50))
        self.btn_back=Button(pygame.Rect(16,h-54,110,34),t("menu_back"),
                             font=self._fs,on_click=self._back,
                             color_bg=(35,35,55),color_hover=(65,65,110))

    def _new_seed(self): self.seed_val=random.randint(1,999999)
    def _pd(self): self.diff_idx=(self.diff_idx-1)%len(DIFFS)
    def _nd(self): self.diff_idx=(self.diff_idx+1)%len(DIFFS)

    def _start(self):
        from game_state import State
        from world.world import World
        from ui.hud import HUD
        g=self.game
        ship_name  = self.name_input.text or "Explorer"
        seed       = self.seed_val
        difficulty = DIFFS[self.diff_idx]
        save_name  = ship_name.replace(" ","_")
        g.reset_session()
        g.ship_name  = ship_name
        g.seed       = seed
        g.difficulty = difficulty
        g.save_name  = save_name
        g.world=World(g.seed,g.difficulty)
        g.world.setup_groups(g)
        g.world.ensure_generated(0,0,g)
        g.hud=HUD(pygame.font.SysFont("Courier New",14),
                  pygame.font.SysFont("Courier New",11))
        e=g.controlled_entity
        if e: g.hud.rebuild_actions(e,g)
        g.state=State.PLAYING

    def _back(self):
        from game_state import State
        self.game.active_menu=SoloSubmenu(self.game)
        self.game.state=State.SOLO_SUBMENU

    def handle_event(self, event):
        self.name_input.handle_event(event)
        for w in [self.btn_seed,self.btn_dl,self.btn_dr,self.btn_start,self.btn_back]:
            w.handle_event(event)

    def update(self): pass

    def draw(self, surface):
        self._draw_bg(surface)
        g=self.game; w,h=g.screen_width,g.screen_height
        ic=g.settings.color("info"); wc=(210,210,210); fx=w//2-200

        title=self._f.render(t("menu_new_game"),True,wc)
        surface.blit(title,(w//2-title.get_width()//2,h//6))

        def lbl(txt,y):
            s=self._fs.render(txt,True,ic); surface.blit(s,(fx,y))

        lbl(t("new_ship_name"), h//3+6)
        self.name_input.draw(surface)

        lbl(t("new_seed"), h//3+50)
        ss=self._fs.render(str(self.seed_val),True,wc)
        surface.blit(ss,(fx+320,h//3+50))
        self.btn_seed.draw(surface)

        lbl(t("new_difficulty"), h//3+92)
        ds=self._fs.render(t(DKEYS[self.diff_idx]),True,wc)
        surface.blit(ds,(fx+214,h//3+92))
        self.btn_dl.draw(surface); self.btn_dr.draw(surface)

        self.btn_start.draw(surface)
        self.btn_back.draw(surface)


class LoadGameMenu(MenuBase):
    VISIBLE = 6
    def __init__(self, game):
        super().__init__(game)
        self._f=_font(22); self._fs=_font(13)
        from saves.save_manager import SaveManager
        self.saves  = SaveManager.list_saves()
        self.sel    = 0
        self.scroll = 0
        w,h=game.screen_width,game.screen_height
        self.btn_back=Button(pygame.Rect(16,h-54,110,34),t("menu_back"),
                             font=self._fs,on_click=self._back,
                             color_bg=(35,35,55),color_hover=(65,65,110))
        self.btn_load=Button(pygame.Rect(w//2-110,h-54,220,34),t("menu_load_game"),
                             font=self._fs,on_click=self._do_load,
                             color_bg=(30,70,30),color_hover=(50,130,50),
                             enabled=bool(self.saves))

    def _back(self):
        from game_state import State
        self.game.active_menu=SoloSubmenu(self.game)
        self.game.state=State.SOLO_SUBMENU

    def _do_load(self):
        if not self.saves: return
        idx=self.scroll+self.sel
        if idx>=len(self.saves): return
        from game_state import State
        from saves.save_manager import SaveManager
        SaveManager.load(self.saves[idx]["file"], self.game)
        self.game.state=State.PLAYING

    def handle_event(self, event):
        self.btn_back.handle_event(event)
        self.btn_load.handle_event(event)
        if event.type==pygame.KEYDOWN:
            if event.key==pygame.K_DOWN:
                if self.sel<min(self.VISIBLE,len(self.saves))-1: self.sel+=1
                elif self.scroll+self.VISIBLE<len(self.saves): self.scroll+=1
            elif event.key==pygame.K_UP:
                if self.sel>0: self.sel-=1
                elif self.scroll>0: self.scroll-=1
            elif event.key in (pygame.K_RETURN,pygame.K_f): self._do_load()
        elif event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
            for i,r in enumerate(self._row_rects):
                if r.collidepoint(event.pos): self.sel=i; break

    def update(self): pass

    def draw(self, surface):
        self._draw_bg(surface)
        g=self.game; w,h=g.screen_width,g.screen_height
        ic=g.settings.color("info"); wc=(210,210,210)

        title=self._f.render(t("menu_load_game"),True,wc)
        surface.blit(title,(w//2-title.get_width()//2,h//6))

        if not self.saves:
            ns=self._fs.render(t("load_no_saves"),True,g.settings.color("neutral"))
            surface.blit(ns,(w//2-ns.get_width()//2,h//2))
        else:
            col_x=[w//2-320, w//2-100, w//2+120, w//2+260]
            hdrs=[t("load_ship_name"),t("load_created"),t("load_playtime"),t("new_difficulty")]
            self._row_rects=[]
            for i,hdr in enumerate(hdrs):
                hs=self._fs.render(hdr,True,ic)
                surface.blit(hs,(col_x[i],h//4))

            row_h=34; base_y=h//4+28
            for i in range(self.VISIBLE):
                idx=self.scroll+i
                if idx>=len(self.saves): break
                sv=self.saves[idx]
                ry=base_y+i*row_h
                rr=pygame.Rect(w//2-320,ry,640,row_h-2)
                self._row_rects.append(rr)
                bg=(60,60,90) if i==self.sel else (30,30,45)
                pygame.draw.rect(surface,bg,rr)
                pygame.draw.rect(surface,(80,80,110),rr,1)
                pts=int(sv["play_time"])
                mm,ss=divmod(pts,60); hh,mm=divmod(mm,60)
                pt_str=f"{hh:02d}:{mm:02d}:{ss:02d}"
                vals=[sv["ship_name"],sv["created"],pt_str,sv.get("difficulty","?")]
                for j,v in enumerate(vals):
                    vs=self._fs.render(str(v),True,wc)
                    surface.blit(vs,(col_x[j],ry+(row_h-2-vs.get_height())//2))

        self.btn_back.draw(surface); self.btn_load.draw(surface)
