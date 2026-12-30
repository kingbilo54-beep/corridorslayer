"""Interior navigation and crew interfaces, shared by mouse and touch."""
import pygame
import hashlib
import json
from dataclasses import asdict
import expedition_checkpoint as checkpoint
import ui_kit as ui
import expedition_system as exp
import interior_crew as crew
import rpg_config
import fortress_interior
import fortress_room_system
from pve_system import PvECombat, stage_enemy_count, normal_spawn_pool

OPS_ROOMS = ("navigation_center", "crew_quarters")


class InteriorOpsUI:
    def _ops_room_layout(self):
        W, H = ui.W, ui.H
        m, gap = ui.margin(), ui.u(8)
        bw = (W - 2*m - gap)//2
        bh = ui.u(38)
        room = self.selected_deck_id
        buttons = {}
        def add(key, x, y, w, h, label, sub="", enabled=True, active=False):
            buttons[key] = ui.Btn(key, pygame.Rect(x,y,w,h), label, sub, ui.CYAN,
                                  enabled=enabled, active=active)
        exit_label = ("ZUR SPIELMODUSWAHL" if getattr(self, "_mode_navigation_origin", False)
                      else "ZUR SCHIFFSMAP")
        add("room_exit", (W-min(ui.u(340), W-2*m))//2, H-ui.u(55),
            min(ui.u(340), W-2*m), ui.u(42), exit_label)
        rank = self.modules.fortress_rooms.get(room, 0)
        run = getattr(self, "_expedition", None) if room == "navigation_center" else None
        pending = self.modules.interior_expeditions["pending"] if room == "navigation_center" else None
        if room == "navigation_center" and getattr(self,"_ops_log_open",False) and not run and not pending:
            add("ops_log",m,H-ui.u(105),bw,bh,"ZUR NAVIGATION")
            page=getattr(self,"_ops_log_page",0)
            add("ops_log_prev",m,ui.u(82),ui.u(52),bh,"‹",enabled=page>0)
            add("ops_log_next",W-m-ui.u(52),ui.u(82),ui.u(52),bh,"›",
                enabled=(page+1)*6<len(self._ops_discoveries()))
            return buttons
        if room == "navigation_center" and run:
            if getattr(self,"_ops_checkpoint_dirty",False):
                add("ops_checkpoint_retry",m,H-ui.u(105),bw,bh,"ERNEUT SPEICHERN","PRÜFPUNKT")
                add("ops_abort",m+bw+gap,H-ui.u(105),bw,bh,"ABBRECHEN","OHNE ERTRAG")
                return buttons
            if run.current is None and not run.done:
                for i, route in enumerate(run.options()):
                    add("ops_route_"+str(route.index), m+(i%2)*(bw+gap),
                        ui.u(82)+(i//2)*(bh+gap), bw,bh,
                        exp.RISK_NAMES[route.risk].upper()+" · "+route.kind.upper(),
                        "ZUSATZROUTE" if route.index >= 4 else "ROUTE WÄHLEN")
            if run.current is None:
                add("ops_extract", m,H-ui.u(105),bw,bh,"AUSFAHRT","ERTRAG SICHERN", bool(run.completed))
                add("ops_abort",m+bw+gap,H-ui.u(105),bw,bh,"ABBRECHEN","OHNE ERTRAG")
            return buttons
        if room == "navigation_center" and pending:
            add("ops_resume",m,H-ui.u(105),bw,bh,"EINSATZ FORTSETZEN","SEED BLEIBT ERHALTEN")
            add("ops_abort",m+bw+gap,H-ui.u(105),bw,bh,"EINSATZ VERWERFEN")
            return buttons
        quote = self._room_upgrade_display_state(room)
        add("room_upgrade_"+room,m,H-ui.u(105),bw,bh,"AUSBAUEN",
            "MAXIMAL" if not quote["quote"] else "RANG "+str(rank+1),quote["enabled"])
        if room == "navigation_center":
            sector = self._ops_sector()
            add("ops_sector_prev",m,ui.u(82),ui.u(52),bh,"‹",enabled=sector>1)
            add("ops_sector_next",W-m-ui.u(52),ui.u(82),ui.u(52),bh,"›",
                enabled=sector<min(15,self.modules.highest_campaign))
            if rank >= 4:
                add("ops_contract",m,ui.u(128),bw,bh,
                    "VERTRAG · "+exp.KINDS[getattr(self,"_ops_contract",0)].upper(),"WECHSELN")
            add("ops_log",m+bw+gap,ui.u(128),bw,bh,"FUNDBUCH","SEKTOREN / FUNDART")
            add("ops_begin",m+bw+gap,H-ui.u(105),bw,bh,"EXPEDITION","ROUTE VORBEREITEN",rank>0)
        else:
            roles = crew.available_roles(rank, self.modules.fortress_rooms)
            selected = getattr(self,"_ops_role",None)
            for i, role in enumerate(crew.ROLES):
                add("ops_role_"+role,m+(i%2)*(bw+gap),ui.u(82)+(i//2)*(bh+gap),bw,bh,
                    crew.LABELS[role].upper(), "BEREIT" if role in roles else "GESPERRT",
                    role in roles, selected==role)
            add("ops_assign",m, H-ui.u(153),bw,bh,"PERSONAL","ZUWEISEN / LÖSEN",selected in roles)
            add("ops_officer",m+bw+gap,H-ui.u(153),bw,bh,"OFFIZIER","AUSWAHL WECHSELN",selected in roles)
            add("ops_apply",m+bw+gap,H-ui.u(105),bw,bh,
                "BESTÄTIGEN" if getattr(self,"_ops_confirm_crew",False) else "ÜBERNEHMEN",
                "TEAMÄNDERUNG PRÜFEN",rank>0)
        return buttons

    def _ops_sector(self):
        return max(1,min(min(15,self.modules.highest_campaign),getattr(self,"_ops_selected_sector",1)))

    def _ops_discoveries(self):
        entries=[]
        for value in self.modules.interior_expeditions["discoveries"]:
            sector,sep,kind=value.partition(":")
            if sep and sector.isdigit() and 1<=int(sector)<=15 and kind in exp.KINDS:
                entries.append((int(sector),kind))
        return sorted(entries)

    def _ops_draft(self):
        if getattr(self,"_ops_crew_draft",None) is None:
            self._ops_crew_draft = [dict(x) for x in self.modules.interior_crew]
        return self._ops_crew_draft

    def _ops_draw_room(self, surface):
        W,H=ui.W,ui.H
        room=self.selected_deck_id
        rank=self.modules.fortress_rooms.get(room,0)
        fortress_interior.draw_entered_room(surface,room,max(0,rank-1),self.elapsed)
        shade=pygame.Surface((W,H),pygame.SRCALPHA)
        shade.fill((2,8,15,170))
        surface.blit(shade,(0,0))
        title="NAVIGATIONSZENTRALE" if room=="navigation_center" else "MANNSCHAFTSQUARTIER"
        ui.heading_text(surface,title,15,ui.CYAN,(W//2,ui.u(14)),"midtop",int(W*.72))
        status=f"RANG {rank} · {self.modules.credits:,} CR · {self.modules.data_cores} CORES"
        ui.text(surface,status,ui.fit_font(status,10,W-ui.u(130)),ui.ICE,(W//2,ui.u(46)),"midtop")
        lines=[]
        if room=="navigation_center":
            run=getattr(self,"_expedition",None)
            pending=self.modules.interior_expeditions["pending"]
            if run:
                lines += [f"EINSATZ {run.id} · {len(run.completed)}/{run.limit} WEGPUNKTE",
                          f"GESICHERT BEI AUSFAHRT · {run.reward()[0]:,} CR"]
                lines += ["Ausfahrt sichert abgeschlossene Wegpunkte. Niederlage verliert den Einsatz."]
                if run.nav_officer and not run.done:
                    stage=exp.STAGES[len(run.completed)]
                    # The v2 loadout sets the combat spawn level to the hull.
                    level=(self.modules.ship_hull_level if self.skill_v2_profile is not None
                           else self.modules.ship_level)
                    families=normal_spawn_pool(run.plan["sector"],stage,level)
                    lines += ["NAVIGATION · MÖGLICHE GEGNER: "+", ".join(k.upper() for k,_ in families)]
                if run.rank>=3 and len(run.completed)+1<run.limit:
                    following=run.routes[len(run.completed)+1][:2]
                    lines += ["NÄCHSTER WEGPUNKT · "+" / ".join(r.kind.upper() for r in following)]
                if getattr(self,"_ops_checkpoint_dirty",False):
                    lines += ["Prüfpunkt nicht gespeichert · vor Fortsetzung erneut speichern."]
            elif pending:
                lines += [f"OFFENER EINSATZ · SEKTOR {pending['sector']} · NG+{pending['ng']}",
                          "Fortsetzen ab letztem Wegpunkt. Der laufende Kampf beginnt erneut.",
                          "Für diesen Einsatz wurde noch nichts gutgeschrieben."]
            else:
                sector=self._ops_sector()
                lines += [f"SEKTOR {sector} · NG+{self.modules.ng_plus}"]
                lines += ["Bergung: zwei Signale antippen. Vermessung: Signal aktivieren und 3 s halten.",
                          "Anomalie: markiertes Ziel rechtzeitig besiegen. Risiko erhöht die Auszahlung."]
            if getattr(self,"_ops_log_open",False) and not run and not pending:
                entries=self._ops_discoveries()
                page=getattr(self,"_ops_log_page",0)
                lines=[f"FUNDBUCH · SEITE {page+1} · {len(entries)} EINTRÄGE"]
                lines += [f"SEKTOR {sector} · {kind.upper()}" for sector,kind in entries[page*6:page*6+6]]
                if not entries:
                    lines += ["Abgeschlossene Expeditionen legen hier ihre Fundarten ab."]
        else:
            draft=self._ops_draft()
            role=getattr(self,"_ops_role",None)
            entry=next((x for x in draft if x["role"]==role),None)
            lines += [" · ".join(crew.LABELS[x["role"]]+(" / "+str(x["officer"]).upper() if x["officer"] else " / PERSONAL") for x in draft) or "KEIN DIENSTPOSTEN BELEGT"]
            if role:
                officer=entry["officer"] if entry else None
                lines += [crew.LABELS[role].upper()+" · "+crew.DETAILS[role]]
                if officer:
                    lines += [officer.upper()+" · "+crew.OFFICER_DUTIES[(role,officer)]]
                else:
                    lines += ["Offizier nur aus eigenen Champions. Dienst schließt Kampfeinsatz aus."]
            else:
                lines += ["Dienstposten auswählen und Personal oder einen passenden Offizier zuweisen."]
            if getattr(self,"_ops_confirm_crew",False):
                removed=crew.officers(draft) & set(k for k in self.summon.equipped if k)
                lines += ["BESTÄTIGEN · Aus Kampfteam entfernt: "+(", ".join(sorted(removed)).upper() or "niemand")]
        if not (getattr(self,"_expedition",None) and room=="navigation_center"):
            d=self._room_upgrade_display_state(room)
            lines += [d["resource_line"],d["requirement_line"]]
        if getattr(self,"_ops_abort_confirm",False) and room=="navigation_center":
            lines += ["ABBRUCH BESTÄTIGEN · Ertrag dieses Einsatzes verfällt. Erneut Abbrechen tippen."]
        # Reserve a separate information band between selectors and actions.
        y=(ui.u(94) if room=="navigation_center" and getattr(self,"_ops_log_open",False) else
           ui.u(218) if room=="crew_quarters" or (getattr(self,"_expedition",None) and not self._expedition.done) else ui.u(174))
        bottom=H-ui.u(160) if room=="crew_quarters" else H-ui.u(111)
        if bottom>y:
            panel=pygame.Rect(ui.margin(),y,W-2*ui.margin(),bottom-y)
            ui.glass_panel(surface,panel,accent=ui.CYAN,radius=ui.u(8),alpha=220)
            line_h=max(1,min(ui.u(21),(panel.h-ui.u(8))//max(1,len(lines))))
            for i,line in enumerate(lines):
                ui.text(surface,line,ui.fit_font(line,10,panel.w-ui.u(16)),ui.ICE,
                        (panel.x+ui.u(8),panel.y+ui.u(4)+i*line_h))
        for b in self._ui.values():
            if b.id=="res_back" or b.id=="snd_res":
                ui.draw_compact_icon_btn(surface,b,pressed=self._pressed(b.id))
            else:
                ui.draw_compact_btn(surface,b,pressed=self._pressed(b.id))

    def _ops_action(self, bid):
        room=self.selected_deck_id
        if room=="navigation_center":
            if bid=="ops_log":
                self._ops_log_open=not getattr(self,"_ops_log_open",False)
                self._ops_log_page=0
            elif bid in ("ops_log_prev","ops_log_next"):
                last=max(0,(len(self._ops_discoveries())-1)//6)
                self._ops_log_page=max(0,min(last,getattr(self,"_ops_log_page",0)+(-1 if bid.endswith("prev") else 1)))
            elif bid=="ops_sector_prev" or bid=="ops_sector_next":
                self._ops_selected_sector=max(1,min(min(15,self.modules.highest_campaign),
                    self._ops_sector()+(-1 if bid.endswith("prev") else 1)))
            elif bid=="ops_contract":
                self._ops_contract=1-getattr(self,"_ops_contract",0)
            elif bid in ("ops_begin","ops_resume"):
                try:
                    if bid=="ops_begin":
                        plan=self.modules.expedition_begin(self._ops_sector(),
                            getattr(self,"_ops_contract",0) if self.modules.fortress_rooms.get(room,0)>=4 else 0)
                    else:
                        plan=self.modules.interior_expeditions["pending"]
                        if not plan:
                            return
                    run=exp.ExpeditionRun(plan,plan["base"],rpg_config.ng_reward_mult(plan["ng"]),
                        any(x["role"]=="navigation" for x in self.modules.interior_crew),
                        any(x["role"]=="navigation" and x["officer"]=="lyra" for x in self.modules.interior_crew))
                    cp=self.modules.interior_expeditions.get("checkpoint") if bid=="ops_resume" else None
                    if cp:
                        if cp["combat"].get("signature") != self._ops_signature():
                            raise ValueError("Ausrüstung geändert · Prüfpunkt nur mit ursprünglicher Konfiguration fortsetzbar.")
                        run.restore_routes(cp["routes"])
                    self._expedition=run
                    self._ops_resume_snapshot=cp["combat"] if cp else None
                    self._ops_combat_started=False
                    self._ops_checkpoint_dirty=False
                    self._ops_abort_confirm=False
                except (ValueError,OSError,KeyError,TypeError) as exc:
                    self.show_message(str(exc))
            elif bid.startswith("ops_route_"):
                self._ops_start_node(int(bid.rsplit("_",1)[1]))
            elif bid=="ops_extract":
                self._ops_close(True)
            elif bid=="ops_abort":
                if getattr(self,"_ops_abort_confirm",False):
                    self._ops_close(False)
                else:
                    self._ops_abort_confirm=True
            return
        if room!="crew_quarters":
            return
        draft=self._ops_draft()
        rank=self.modules.fortress_rooms.get("crew_quarters",0)
        allowed=crew.available_roles(rank,self.modules.fortress_rooms)
        if bid.startswith("ops_role_"):
            role=bid[len("ops_role_"):]
            if role in allowed:
                self._ops_role=role
        elif bid=="ops_assign":
            role=getattr(self,"_ops_role",None)
            if role not in allowed:
                return
            entry=next((x for x in draft if x["role"]==role),None)
            if entry:
                draft.remove(entry)
            elif len(draft)<crew.slots(rank):
                draft.append({"role":role,"officer":None})
            else:
                self.show_message("ALLE DIENSTPOSTEN BELEGT · ZUERST EINEN LÖSEN")
            self._ops_confirm_crew=False
        elif bid=="ops_officer":
            role=getattr(self,"_ops_role",None)
            entry=next((x for x in draft if x["role"]==role),None)
            if entry:
                options=[None]+[k for k in crew.officers_for(role) if self.summon.owned.get(k,0)]
                entry["officer"]=options[(options.index(entry["officer"])+1)%len(options)]
                self._ops_confirm_crew=False
        elif bid=="ops_apply":
            if not getattr(self,"_ops_confirm_crew",False):
                self._ops_confirm_crew=True
                return
            try:
                self.modules.configure_interior_crew(draft,self.summon)
                self._ops_confirm_crew=False
                self.show_message("DIENSTPOSTEN GESPEICHERT")
                self._sync_modules_to_combat()
            except (ValueError,OSError) as exc:
                self.show_message(str(exc))
                self._ops_confirm_crew=False

    def _ops_signature(self):
        v2=dict(self.skill_v2_profile.ranks) if self.skill_v2_profile is not None else None
        values={"ship":self.modules.ship_hull_level,
            "modules":{k:v.level for k,v in self.modules.modules.items()},
            "rooms":self.modules.fortress_rooms,"crew":self.modules.interior_crew,
            "champions":self.summon.equipped,"owned":self.summon.owned,
            "champ_levels":self.summon.champion_levels,"player":self.rpg.level,
            "v2":v2,"legacy":None if v2 is not None else self.skills.modifiers(),
            "hangar":self.modules.interior_hangar_slots,"hangar_rank":self.modules.interior_hangar_rank,
            "command":self.modules.interior_command_loadout,"energy":self.modules.interior_energy_config,
            "research":self.modules.research_view()["loadout"],"ng":self.modules.ng_plus}
        return hashlib.sha256(json.dumps(values,sort_keys=True,allow_nan=False).encode()).hexdigest()

    def _ops_save_checkpoint(self):
        try:
            snap=checkpoint.capture(self.pve,self._ops_signature())
            self.modules.expedition_checkpoint(self._expedition,snap)
            self._ops_checkpoint_dirty=False
        except (ValueError,OSError,TypeError) as exc:
            self._ops_checkpoint_dirty=True
            self.show_message(str(exc))

    def _ops_start_node(self,index):
        run=getattr(self,"_expedition",None)
        if not run:
            return
        previous_nav=run.nav_used
        try:
            route=run.start_node(index)
        except ValueError as exc:
            self.show_message(str(exc))
            return
        stage=exp.STAGES[len(run.completed)]
        if not getattr(self,"_ops_combat_started",False):
            self._collect_idle_loot()
            self.idle_mode=False
            self.active_ship_mission_id=None
            self.pve=PvECombat(is_idle=False,campaign_id=run.plan["sector"],stage_id=stage,
                ship_level=self.modules.ship_level,is_repeat=True,ng_plus=run.plan["ng"])
            self.pve.expedition_mode=True
            self._prepare_room_loadout(self.pve)
            self._sync_modules_to_combat(new_round=True)
            self.pve.ng_plus=run.plan["ng"]
            if getattr(self,"_ops_resume_snapshot",None):
                try:
                    checkpoint.restore(self.pve,self._ops_resume_snapshot,self._ops_signature())
                except (ValueError,TypeError,KeyError) as exc:
                    run.current=None
                    run.nav_used=previous_nav
                    self.show_message(str(exc))
                    return
                self._ops_resume_snapshot=None
            self._ops_combat_started=True
        else:
            self.pve.stage_id=stage
            self.pve.stage_cleared=False
            self.pve.projectiles.clear()
        self.pve.spawn_queue=stage_enemy_count(stage)+exp.RISK_GROUPS[route.risk]
        self.pve.spawn_timer=.1
        self._ops_abort_confirm=False
        self.state=self.PLAYING

    def _ops_close(self,success):
        run=getattr(self,"_expedition",None)
        try:
            before = self.quests.serialize()
            if success and run and run.id not in self.modules.interior_expeditions["paid"]:
                self.quests.record_mode("expeditions")
            result=self.modules.expedition_finish(run if success else None)
        except (ValueError,OSError) as exc:
            self.quests.restore(before)
            self.show_message(str(exc))
            return
        self._expedition=None
        self._ops_combat_started=False
        self._ops_resume_snapshot=None
        self._ops_checkpoint_dirty=False
        self._ops_abort_confirm=False
        self.state=self.RESEARCH
        self.show_message(f"AUSFAHRT · +{result[0]:,} CR / +{result[1]} CORES" if success else "EINSATZ BEENDET")

    def _ops_advance(self,dt):
        run=getattr(self,"_expedition",None)
        if not run:
            return
        run.advance(dt,self.pve)
        if self.pve.is_defeated:
            if self.pve.command_room:
                self.pve.command_room.settle(self.pve._command_pay)
            self._ops_close(False)
            return
        if self.pve.stage_cleared and run.objective_done():
            # A waypoint ends combat. Pay deferred Bastion damage before saving
            # or extracting, so leaving an expedition cannot erase the debt.
            if self.pve.command_room:
                self.pve.command_room.settle(self.pve._command_pay)
            if self.pve.is_defeated:
                self._ops_close(False)
                return
            run.finish_node(self.pve)
            self._ops_save_checkpoint()
            self.state=self.RESEARCH

    def _ops_world(self, surface, transform):
        self._ops_hits=[]
        run=getattr(self,"_expedition",None)
        if not run or not run.current or self.idle_mode:
            return
        s,ox,oy=transform
        def point(x,y):
            return round(ox+x*s),round(oy+y*s)
        route=run.current
        if route.kind in ("Bergung","Vermessung"):
            coords=((480,140),(570,405)) if route.kind=="Bergung" else ((510,270),)
            for i,(x,y) in enumerate(coords):
                p=point(x,y)
                done=(i in run.marks) if route.kind=="Bergung" else run.objective_done()
                rad=max(12,round(16*s))
                color=ui.GREEN if done else ui.CYAN
                pygame.draw.circle(surface,color,p,rad,2)
                pygame.draw.line(surface,color,(p[0]-rad//2,p[1]),(p[0]+rad//2,p[1]),2)
                pygame.draw.line(surface,color,(p[0],p[1]-rad//2),(p[0],p[1]+rad//2),2)
                self._ops_hits.append((pygame.Rect(p[0]-rad-5,p[1]-rad-5,2*rad+10,2*rad+10),i))
        elif run.anomaly_target and run.anomaly_target.hp>0:
            e=run.anomaly_target
            p=point(e.x,e.y)
            pygame.draw.circle(surface,ui.AMBER,p,max(15,round(25*s)),2)
        label=("BERGUNG · "+str(len(run.marks))+"/2" if route.kind=="Bergung" else
               f"VERMESSUNG · {run.scan_time:.1f}/{exp.SCAN_SECONDS:.0f} S" if route.kind=="Vermessung" else
               "ANOMALIE · ZIEL MARKIERT" if run.anomaly_target and not run.anomaly_resolved else "ANOMALIE")
        if self.pve.stage_cleared and not run.objective_done():
            label+=" · SIGNAL WÄHLEN"
        ui.text(surface,label,ui.fit_font(label,10,ui.W-ui.u(40)),ui.CYAN,(ui.W//2,ui.H-ui.u(94)),"midtop")

    def _ops_world_release(self,pos,index):
        run=getattr(self,"_expedition",None)
        if run and any(i==index and r.collidepoint(pos) for r,i in getattr(self,"_ops_hits",())):
            run.mark(index)
