"""Endless setup, checkpoint and run lifecycle for the regular PvE interface."""
from copy import deepcopy
import time
import pygame
import ui_kit as ui
import endless_system as es
import endless_combat as ec
import expedition_checkpoint as cp
from pve_system import PvECombat

SUPPLY_NAMES = {"repair":"Reparatur +10 %", "defense":"Defensivladung +1",
                "cell":"Leih-Reparaturzelle +1", "scan":"Scanladung +1",
                "ammo":"Munition +1", "command":"Kommandopunkte +20"}


def record_lines(row):
    stats = row["stats"]
    lines = [f"Abschüsse {stats.get('kills',0)} · Zeit {stats.get('seconds',0):.1f} s",
             f"Erhaltener Schaden {stats.get('damage',0):.0f} · Verhindert {stats.get('prevented',0):.0f}",
             f"Heilung {stats.get('healing',0):.0f} · Verbrauch {stats.get('resources',0)}",
             f"Credits {stats.get('credits',0)} · Cores {stats.get('cores',0)} · Juwelen {stats.get('jewels',0)}",
             f"Verfallen {stats.get('lost_credits',0)} C / {stats.get('lost_cores',0)} DC",
             f"Limit {stats.get('capped_credits',0)} C / {stats.get('capped_cores',0)} DC"]
    for field,label in (("sources","Schadensquellen"),("abilities","Fähigkeiten"),
                        ("by_type","Wellentypen"),("challenges","Herausforderungen")):
        values = stats.get(field,{})
        if not values: continue
        lines.append(label.upper())
        for key,value in sorted(values.items()):
            if field == "by_type":
                lines.append(f"{es.TYPE_NAMES.get(key,key)} · {value.get('waves',0)} Wellen · {value.get('seconds',0):.1f} s")
            elif field == "challenges":
                lines.append(f"{es.RISK_NAMES.get(key,key)} · {value} Wellen")
            else:
                lines.append(f"{key}: {value:.0f}")
    return lines


class EndlessUI:
    ENDLESS_SETUP = "endless_setup"
    ENDLESS_CHECKPOINT = "endless_checkpoint"
    ENDLESS_RESULT = "endless_result"
    ENDLESS_RECORDS = "endless_records"

    def _endless_cells_available(self):
        stock = getattr(self.modules,"repair_cells",0)
        if not getattr(self,"_endless_active",False): return stock
        run = self.modules.endless.get("pending") or {}
        director = getattr(self,"_endless_director",None)
        return max(0,stock-(director.cells_spent if director else 0)) + max(
            0,run.get("loan_cells",0)-(director.loans_used if director else 0))

    def _endless_unlocked(self):
        return self.modules.highest_campaign >= 2 or (1,15) in self.modules.completed_stages

    def _endless_open(self):
        if not self._endless_unlocked(): return False
        self._endless_active = False
        self._endless_selection = dict(sector=1, ng=0, pressure=0, risk="standard")
        self.state = self.ENDLESS_SETUP
        return True

    def _endless_save(self):
        if not self._save_modules():
            raise OSError(self.modules.save_error or "Endless konnte nicht gespeichert werden.")

    def _endless_transaction(self, action):
        ledger = deepcopy(self.modules.endless)
        wallet = (self.modules.credits,self.modules.data_cores,self.rpg.quantum,self.modules.repair_cells)
        milestones = self.milestones.serialize()
        quests = self.quests.serialize()
        try:
            result = action()
            self._endless_sync_milestones()
            self._endless_save()
            return result
        except (OSError,ValueError,TypeError,KeyError):
            self.modules.endless = ledger
            self.modules.credits,self.modules.data_cores,self.rpg.quantum,self.modules.repair_cells = wallet
            self.milestones.restore(milestones)
            self.quests.restore(quests)
            raise

    def _endless_sync_milestones(self):
        p = self.milestones.progress
        p["endless_wave"] = max(p.get("endless_wave",0),self.modules.endless["highest_wave"])
        p["campaign_unique"] = max(p.get("campaign_unique",0),len(set(self.modules.completed_stages)))

    def _endless_snapshot(self):
        snap = ec.capture(self.pve,self._ops_signature())
        snap["movement_time"] = self.movement.time
        return snap

    def _endless_setup_combat(self,run):
        self.idle_mode = False
        self.active_ship_mission_id = None
        self.pve = PvECombat(is_idle=False,campaign_id=run["sector"],stage_id=3,
                             ship_level=self.modules.ship_level,is_repeat=True,ng_plus=run["ng"])
        self._prepare_room_loadout(self.pve)
        self._sync_modules_to_combat(new_round=True)
        self.pve.ng_plus = run["ng"]
        self.pve.expedition_mode = True
        import fortress_room_system
        self.pve.endless_repair_capacity = max(0,int(self.modules.fortress_rooms.get("production",0)))
        self.pve.endless_scan_capacity = fortress_room_system.scan_capacity(self.modules.fortress_rooms)
        if run.get("snapshot"):
            ec.restore(self.pve,run["snapshot"],self._ops_signature())
            self.movement.time = run["snapshot"].get("movement_time",self.movement.time)
            self.movement.update(0)

    def _endless_start(self,resume=False):
        try:
            if resume:
                run = self.modules.endless["pending"]
                if not run or run["signature"] != self._ops_signature():
                    raise ValueError("Ausrüstung geändert. Gespeicherten Lauf verwerfen oder Ausrüstung wiederherstellen.")
            else:
                sel = self._endless_selection
                def create():
                    if sel["risk"] not in ec.available_risks(sel["sector"]):
                        raise ValueError("Herausforderung benötigt eine fehlende Gegnerrolle.")
                    refs = ec.available_bosses(sel["sector"],self.modules.completed_stages,
                        self.modules.completed_campaigns,self.modules.highest_campaign)
                    return es.begin(self.modules.endless,sel["sector"],sel["ng"],sel["pressure"],
                        sel["risk"],self.modules.highest_campaign,self.modules.ng_plus,self._ops_signature(),refs)
                run = self._endless_transaction(create)
            self._endless_setup_combat(run)
            self._endless_active = True
            if run.get("at_checkpoint"):
                self.state = self.ENDLESS_CHECKPOINT
            else:
                self._endless_begin_wave()
        except (ValueError,OSError,KeyError,TypeError) as exc:
            self._endless_active = False
            self.show_message(str(exc),5.)

    def _endless_begin_wave(self):
        run = self.modules.endless["pending"]
        director = ec.Director(run)
        if run.get("at_checkpoint") or not run.get("snapshot"):
            def save_start():
                run["at_checkpoint"] = False
                run["snapshot"] = self._endless_snapshot()
            self._endless_transaction(save_start)
        director.start(self.pve)
        director.remember_resources(self.pve)
        self._endless_director = director
        self._endless_active = True
        self.state = self.PLAYING

    def _endless_advance(self,dt):
        director = self._endless_director
        run = self.modules.endless["pending"]
        director.elapsed += max(0.,dt)
        if self.pve.is_defeated:
            self._endless_finish("defeat")
            return
        if not self.pve.stage_cleared:
            return
        before = self._endless_snapshot()
        before_metrics = director.metrics.copy()
        def finish_wave():
            self.modules.repair_cells -= director.cells_spent
            run["loan_cells"] = max(0,run.get("loan_cells",0)-director.loans_used)
            metrics = director.result(self.pve)
            metrics["sources"] = dict(director.sources)
            metrics["abilities"] = dict(director.abilities)
            first,boss = es.complete_wave(self.modules.endless,run,director.elapsed,metrics)
            if first: self.rpg.add_quantum(1)
            if boss:
                self.quests.record_mode("endless")
                credits,cores = es.bank(self.modules.endless,run,time.time(),self._endless_log_bonus(run))
                self.modules.credits += credits
                self.modules.data_cores += cores
                run["stats"]["healing"] += self.pve._heal_player(.05*self.pve.max_player_hp,"checkpoint")
            # No targets survive a cleared wave; discard residual ordnance at
            # this boundary on both continuous play and checkpoint recovery.
            self.pve.projectiles.clear()
            self.pve.boss_bombs.clear()
            self.pve.boss_spikes.clear()
            self.pve.boss_active_beams.clear()
            run["snapshot"] = self._endless_snapshot()
            return boss
        try:
            boss = self._endless_transaction(finish_wave)
        except (ValueError,OSError,KeyError,TypeError) as exc:
            # Failed writes leave the completed wave eligible for a retry.
            director.run = self.modules.endless["pending"]
            director.metrics = before_metrics
            ec.restore(self.pve,before,self._ops_signature())
            self.show_message(str(exc),4.)
            return
        self._endless_detach_director()
        if boss:
            self.state = self.ENDLESS_CHECKPOINT
        else:
            try: self._endless_begin_wave()
            except (ValueError,OSError,KeyError,TypeError) as exc:
                self._endless_active = False
                self.state = self.ENDLESS_SETUP
                self.show_message(str(exc),4.)

    def _endless_log_bonus(self,run):
        runtime = self.pve.logistics_runtime
        if not runtime: return 0.
        base = es.base_credit(run["sector"])
        baseline,total = runtime.stats.credits(base,getattr(self.pve,"v2_radar_level",1))
        return min(.15,max(0.,(total-baseline)/base))

    def _endless_detach_director(self):
        director = getattr(self,"_endless_director",None)
        if director:
            director.stop(self.pve)
        self._endless_director = None

    def _endless_finish(self,outcome):
        run = self.modules.endless["pending"]
        def finish():
            if outcome == "defeat":
                director = getattr(self,"_endless_director",None)
                if director:
                    self.modules.repair_cells -= director.cells_spent
                    run["loan_cells"] = max(0,run.get("loan_cells",0)-director.loans_used)
                    run["stats"]["seconds"] += director.elapsed
                    for k,v in director.result(self.pve).items():
                        if k in run["stats"]: run["stats"][k] += max(0,v)
                    for field,values in (("sources",director.sources),("abilities",director.abilities)):
                        target = run["stats"].setdefault(field,{})
                        for key,value in values.items(): target[key] = target.get(key,0)+value
            es.record(self.modules.endless,run,outcome)
        try:
            self._endless_transaction(finish)
        except (ValueError,OSError,TypeError) as exc:
            self.show_message(str(exc),5.)
            return
        self._endless_result = deepcopy(run["stats"])
        self._endless_result.update(wave=run["next_wave"]-1,outcome=outcome)
        self._endless_detach_director()
        self._endless_active = False
        self.state = self.ENDLESS_RESULT

    def _endless_action(self,bid):
        if bid == "end_records":
            self._endless_record_page = 0
            self._endless_record_key = None
            self.state = self.ENDLESS_RECORDS
            return
        if self.state == self.ENDLESS_RECORDS:
            if bid == "end_records_back": self.state = self.ENDLESS_SETUP
            elif bid == "end_records_prev":
                self._endless_record_page = max(0,self._endless_record_page-1)
            elif bid == "end_records_next": self._endless_record_page += 1
            elif bid == "end_detail_next":
                row = self.modules.endless["records"].get(getattr(self,"_endless_record_key",None))
                pages = max(1,(len(record_lines(row))+4)//5) if row else 1
                self._endless_detail_page = (getattr(self,"_endless_detail_page",0)+1)%pages
            elif bid.startswith("end_record_"):
                keys = sorted(self.modules.endless["records"])
                index = int(bid.rsplit("_",1)[1])
                if index < len(keys):
                    self._endless_record_key = keys[index]
                    self._endless_detail_page = 0
            return
        if bid == "end_back":
            if getattr(self,"_endless_active",False):
                self._endless_detach_director()
                self._endless_active = False
            self.state = self.MODES
            return
        if self.state == self.ENDLESS_SETUP:
            sel = self._endless_selection
            if bid.startswith("end_sel_"):
                _,_,key,delta = bid.split("_")
                delta = int(delta)
                if key == "sector":
                    sel[key] = max(1,min(min(15,self.modules.highest_campaign),sel[key]+delta))
                    if sel["risk"] not in ec.available_risks(sel["sector"]): sel["risk"] = "standard"
                elif key == "ng": sel[key] = max(0,min(self.modules.ng_plus,sel[key]+delta))
                elif key == "pressure":
                    cap = 2 if self.modules.endless["highest_wave"] >= 150 else 1 if self.modules.endless["highest_wave"] >= 50 else 0
                    sel[key] = max(0,min(cap,sel[key]+delta))
                elif key == "risk":
                    choices = ec.available_risks(sel["sector"])
                    sel[key] = choices[(choices.index(sel[key])+delta)%len(choices)]
            elif bid == "end_start": self._endless_start()
            elif bid == "end_resume": self._endless_start(True)
            elif bid == "end_safe_exit":
                try:
                    run = self.modules.endless["pending"]
                    if not run or not run["at_checkpoint"]: raise ValueError("Kein sicherer Prüfpunkt.")
                    self._endless_transaction(lambda: es.record(self.modules.endless,run,"extracted"))
                    self._endless_result = dict(run["stats"],wave=run["next_wave"]-1,outcome="extracted")
                    self.state = self.ENDLESS_RESULT
                except (ValueError,OSError) as exc: self.show_message(str(exc))
            elif bid == "end_discard": self._endless_discard = True
            elif bid == "end_cancel": self._endless_discard = False
            elif bid == "end_confirm":
                try:
                    def discard():
                        run = self.modules.endless["pending"]
                        if run: es.record(self.modules.endless,run,"abandoned")
                    self._endless_transaction(discard)
                    self._endless_discard = False
                except (ValueError,OSError) as exc: self.show_message(str(exc))
        elif self.state == self.ENDLESS_CHECKPOINT:
            run = self.modules.endless["pending"]
            if bid == "end_risk_next":
                choices = ec.available_risks(run["sector"])
                def change():
                    risk = choices[(choices.index(run["risk"])+1)%len(choices)]
                    es.select_section_risk(run,risk,choices)
                try: self._endless_transaction(change)
                except (ValueError,OSError) as exc: self.show_message(str(exc))
            elif bid == "end_continue":
                try: self._endless_begin_wave()
                except (ValueError,OSError,TypeError) as exc: self.show_message(str(exc))
            elif bid == "end_extract": self._endless_finish("extracted")
            elif bid.startswith("end_supply_"):
                key = bid[len("end_supply_"):]
                def supply():
                    ec.apply_supply(self.pve,run,key)
                    if key == "cell": run["loan_cells"] = run.get("loan_cells",0)+1
                    run["snapshot"] = self._endless_snapshot()
                # Roll back the combat change as well if the disk write fails.
                snap = self._endless_snapshot()
                try: self._endless_transaction(supply)
                except (ValueError,OSError,TypeError) as exc:
                    ec.restore(self.pve,snap,self._ops_signature())
                    self.show_message(str(exc))
        elif self.state == self.ENDLESS_RESULT:
            self.state = self.MODES

    def _endless_layout(self):
        W,H = ui.W,ui.H
        m = ui.margin()
        width = min(ui.u(580),W-2*m)
        x = (W-width)//2
        bh, gap = ui.u(39),ui.u(5)
        buttons = {}
        def add(key,xx,yy,ww,label,sub="",enabled=True):
            buttons[key] = ui.Btn(key,pygame.Rect(xx,yy,ww,bh),label,sub,ui.CYAN,enabled=enabled)
        y = ui.u(78)
        if self.state == self.ENDLESS_RECORDS:
            keys = sorted(self.modules.endless["records"])
            page = getattr(self,"_endless_record_page",0)
            for i,key in enumerate(keys[page*3:page*3+3]):
                r = self.modules.endless["records"][key]
                add("end_record_"+str(page*3+i),x,y+i*(bh+gap),width,
                    f"Welle {r['wave']} · {r['seconds']:.0f} s",key)
            yy = y+3*(bh+gap)
            add("end_records_prev",x,yy,width//3,"‹",enabled=page>0)
            add("end_records_next",x+width*2//3,yy,width//3,"›",enabled=(page+1)*3<len(keys))
            if getattr(self,"_endless_record_key",None) in self.modules.endless["records"]:
                add("end_detail_next",x,yy+bh+gap,width,"DETAILS WECHSELN","Übersicht · Schaden · Fähigkeiten · Wellen")
            add("end_records_back",x,H-ui.u(47),width,"ZURÜCK")
            return buttons
        if self.state == self.ENDLESS_SETUP:
            pending = self.modules.endless["pending"]
            if pending:
                if getattr(self,"_endless_discard",False):
                    add("end_confirm",x,y,width,"LAUF VERWERFEN","Ungesicherte Abschnittserträge gehen verloren")
                    add("end_cancel",x,y+bh+gap,width,"ABBRECHEN")
                else:
                    add("end_resume",x,y,width,"LAUF FORTSETZEN",f"Welle {pending['next_wave']} · S{pending['sector']} · NG+{pending['ng']}")
                    if pending.get("at_checkpoint"):
                        add("end_safe_exit",x,y+bh+gap,width,"SICHERE AUSFAHRT","Auch bei geänderter Ausrüstung")
                    add("end_discard",x,y+(2 if pending.get("at_checkpoint") else 1)*(bh+gap),
                        width,"LAUF VERWERFEN","Bestätigung erforderlich")
            else:
                sel = self._endless_selection
                for i,key in enumerate(("sector","ng","pressure","risk")):
                    yy = y+i*(bh+gap)
                    add("end_sel_"+key+"_-1",x,yy,ui.u(42),"−")
                    label = {"sector":"Startsektor","ng":"NG+","pressure":"Druck","risk":"Herausforderung"}[key]
                    value = es.RISK_NAMES[sel[key]] if key == "risk" else sel[key]
                    # The centre is a display button, disabled for input.
                    add("end_label_"+key,x+ui.u(47),yy,width-ui.u(94),f"{label} · {value}",enabled=False)
                    add("end_sel_"+key+"_1",x+width-ui.u(42),yy,ui.u(42),"+")
                add("end_start",x,y+4*(bh+gap),width,"ENDLESS STARTEN","Deterministischer PvE-Lauf")
        elif self.state == self.ENDLESS_CHECKPOINT:
            run = self.modules.endless["pending"]
            choices = ec.supply_choices(self.pve,run)
            add("end_continue",x,y,width,"WEITER","Nächsten Abschnitt starten")
            add("end_extract",x,y+bh+gap,width,"SICHERE AUSFAHRT","Rekord sichern")
            add("end_risk_next",x,y+2*(bh+gap),width,"HERAUSFORDERUNG WECHSELN",
                es.RISK_NAMES[run["risk"]]+" · nächster Abschnitt")
            # Two columns keep all supply choices accessible on small screens.
            for i,key in enumerate(choices):
                col,row = i%2,i//2
                add("end_supply_"+key,x+col*(width//2+gap//2),y+(row+3)*(bh+gap),
                    width//2-gap//2,SUPPLY_NAMES[key],"Versorgung")
        else:
            add("end_back",x,y,width,"ZUR MODUSAUSWAHL")
        if self.state == self.ENDLESS_SETUP:
            add("end_records",x,H-ui.u(95),width,"REKORDE","Laufstatistiken")
        if self.state != self.ENDLESS_RESULT:
            add("end_back",x,H-ui.u(47),width,"ZURÜCK","Modusauswahl")
        return buttons

    def draw_endless(self,surface):
        W,H = ui.W,ui.H
        surface.fill(ui.VOID)
        ui.heading_text(surface,"ENDLESS",18,ui.CYAN,(W//2,ui.u(12)),"midtop")
        if self.state == self.ENDLESS_SETUP:
            title = "Gespeicherter Lauf" if self.modules.endless["pending"] else "Startkonfiguration"
        elif self.state == self.ENDLESS_RECORDS:
            title = "Persönliche Rekorde"
        elif self.state == self.ENDLESS_CHECKPOINT:
            run = self.modules.endless["pending"]
            title = f"Prüfpunkt {run['checkpoint']} · Hülle {100*self.pve.player_hp/max(1.,self.pve.max_player_hp):.0f} %"
            paid = run.get("last_payout")
            if paid:
                title += f" · +{paid['credits']} Credits · +{paid['cores']} DC"
                if paid["limited"]:
                    title += " · 24-h-Limit"
        else:
            result = getattr(self,"_endless_result",{})
            title = f"{'Ausfahrt' if result.get('outcome') == 'extracted' else 'Lauf beendet'} · Welle {result.get('wave',0)}"
        ui.text(surface,title,ui.fit_font(title,10,W-2*ui.margin()),ui.MUTED,(W//2,ui.u(49)),"midtop")
        self._ui = self._endless_layout()
        for bid,b in self._ui.items():
            if bid.startswith("end_label_"):
                ui.glass_panel(surface,b.rect,accent=ui.VIOLET, radius=ui.u(12),alpha=220)
                ui.text(surface,b.label,ui.fit_font(b.label,11,b.rect.w-ui.u(16)),
                        ui.WHITE,b.rect.center,"center")
            else:
                ui.draw_compact_btn(surface,b,pressed=self._pressed(bid))
        if self.state == self.ENDLESS_RECORDS:
            row = self.modules.endless["records"].get(getattr(self,"_endless_record_key",None))
            if row:
                lines = record_lines(row)
                page = getattr(self,"_endless_detail_page",0)
                lines = lines[page*5:page*5+5]
                for i,line in enumerate(lines[:5]):
                    ui.text(surface,line,ui.fit_font(line,8,W-ui.u(30)),ui.AMBER,
                            (W//2,ui.u(320)+i*ui.u(13)),"midtop")
        if self.state == self.ENDLESS_RESULT:
            result = getattr(self,"_endless_result",{})
            label=(f"Zeit {result.get('seconds',0):.0f} s · Credits {result.get('credits',0)} · "
                   f"Cores {result.get('cores',0)} · Juwelen {result.get('jewels',0)}")
            ui.text(surface,label,ui.fit_font(label,10,W-ui.u(30)),ui.AMBER,
                    (W//2,ui.u(145)),"midtop")
        if self.state == self.ENDLESS_SETUP:
            records = self.modules.endless["records"]
            label=f"Bestwert · Welle {self.modules.endless['highest_wave']} · {len(records)} Rekordklassen"
            ui.text(surface,label,ui.fit_font(label,9,W-ui.u(30)),ui.AMBER,
                    (W//2,H-ui.u(108)),"midbottom")
            if not self.modules.endless["pending"]:
                risk=self._endless_selection["risk"]
                desc={"standard":"Standard · keine zusätzliche Herausforderung",
                      "storm":"+4 Gegner · schwächere Einzelziele",
                      "armor":"Weniger Gegner · mehr Hülle",
                      "ranged":"Mehr Fernkampfgegner",
                      "close":"Mehr Nahkampfdruck · zusätzlicher Angriffsplatz",
                      "switch":"Zwei aufeinanderfolgende Rollenblöcke",
                      "boss":"Weniger Gegner · stärkerer Boss"}[risk]
                ui.text(surface,desc,ui.fit_font(desc,9,W-ui.u(30)),ui.MUTED,
                        (W//2,ui.u(310)),"midtop")
                if "ranged" not in ec.available_risks(self._endless_selection["sector"]):
                    note = "Fernfeuer und Wechselverband gesperrt · keine Fernkämpfer"
                    ui.text(surface,note,ui.fit_font(note,8,W-ui.u(30)),ui.MUTED,
                            (W//2,ui.u(326)),"midtop")

    def draw_endless_hud(self,surface):
        if not getattr(self,"_endless_active",False): return
        run = self.modules.endless["pending"]
        director = getattr(self,"_endless_director",None)
        if not run or not director: return
        wave = run["next_wave"]
        period = 10 if wave <= 200 else 5
        next_boss = ((wave+period-1)//period)*period
        label = f"ENDLESS · W{wave} · {es.TYPE_NAMES[es.wave_type(wave)]} · Boss W{next_boss}"
        ui.text(surface,label,ui.fit_font(label,9,int(ui.W*.36)),ui.AMBER,
                (ui.u(10),ui.u(8)),"topleft")
