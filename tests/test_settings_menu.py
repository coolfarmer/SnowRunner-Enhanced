"""Exercise the shipped menu against disposable VM metadata in embedded GumJS."""
import json
from pathlib import Path
import unittest
from native_host import NativeDevice

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = r'''
rpc.exports.run=(scenario)=>{
 const keep=[],alloc=n=>{const p=Memory.alloc(n);p.writeByteArray(new Uint8Array(n));keep.push(p);return p;};
 const pool=alloc(32768),slot=alloc(8);slot.writePointer(pool);let offset=0;
 const names=new Map();function name(s){if(!names.has(s)){names.set(s,offset);pool.add(offset).writeUtf8String(s);offset+=s.length+1;}return names.get(s);}
 function klass(n,members=[]){
  const c=alloc(128),table=alloc(100*32);c.add(0x18).writeU32(name(n));c.add(0x58).writePointer(table);c.add(0x60).writeU32(100);
  for(let i=0;i<100;i++)table.add(i*32).writeU32(name('_'+i));
  for(const [n,id,kind] of members){const e=table.add(id*32),d=alloc(128);e.writeU32(name(n));e.add(4).writeU8(kind);e.add(8).writePointer(d);d.add(0x50).writeU32(id);}
  return c;
 }
 const tag=p=>p.or('0x20000000000000'),untag=p=>p.and('0xffffffffffff');
 function object(c){const p=alloc(1024);p.add(0x18).writePointer(c);return p;}
 const put=(p,id,v)=>p.add(0x30+id*8).writePointer(v);
 function descriptor(c,id){return c.add(0x58).readPointer().add(id*32+8).readPointer();}
 function type(c){const p=alloc(48);p.add(8).writeU32(c.add(0x18).readU32());p.add(32).writePointer(c.or('0x3000000000000'));return p.or('0x30000000000000');}
 const props=a=>a.map(([n,id])=>[n,id,5]);
 const settingsClass=klass('UiSettingsController',[...props([['view',5],['deviceListener',8],['uiSystem',9],['localizationUpdateNotifier',11],['inputScreen',54],['settings',56],['tabBar',57],['activeTabs',63]]),['GetView',34,2],['InitContent',20,2],['SetForLocale',33,2],['UpdateViewData',24,2]]);
 const gammaClass=klass('UiOneSettingSliderGammaController',[...props([['view',5],['uiSystem',9],['header',39],['desc',40],['shouldBeVisible',41],['minValue',50],['maxValue',51],['defaultValue',52],['stepInterval',53],['textfield',54]]),['Init',13,2],['SetForLocale',33,2]]);
 const sliderClass=klass('UiOneSettingSliderController',props([['header',39],['view',5],['hackCurrent',55],['textfield',54]]));
 gammaClass.add(0x20).writePointer(sliderClass);
 const viewClass=klass('SliderView',[...props([['uiObjectDesc',5],['changeSound',31],['descriptionImage',32],['textFormat',41]]),['GetUiObject',25,2]]);
 const barClass=klass('TabBar',[['items',65,5],['CreateItem',52,2],['UnsubscribeContent',29,2],['SubscribeContent',28,2],['Show',16,2],['UpdateTabsOffset',82,2]]);
 const presetClass=klass('Preset',[['name',6,5]]),arrayClass=klass('array');
 function array(n){const a=object(arrayClass);a.add(0x40).writePointer(alloc(128));a.add(0x48).writeU32(n);return a;}
 const self=object(settingsClass),gamma=object(gammaClass),bar=object(barClass),tabs=array(7),items=array(7),system=object(klass('System',[['GetCurrentLocale',70,2]]));
 const stepMembers=[...props([['view',5],['uiSystem',9],['header',39],['desc',40],['shouldBeVisible',41],['defaultStepperIndex',50],['hackCurrent',51]]),['SetForLocale',33,2],['Init',13,2],['CreateInitialData',27,2]];
 const onOff=klass('UiOneSettingStepperOnOff',stepMembers),derived=klass('NativeToggle',stepMembers),step=object(derived);
 const initializerConstants=alloc(32);initializerConstants.add(8).writePointer(type(arrayClass));
 descriptor(onOff,27).add(0x50).writePointer(initializerConstants);descriptor(onOff,27).add(0x58).writeU32(4);
 derived.add(0x20).writePointer(onOff);
 const stepView=klass('UiOneSettingStepperView',[...props([['uiObjectDesc',5],['changeSound',31],['descriptionImage',32],
    ['updateCurrentWithoutNotification',41]]),['UpdateStepperCurrent',43,2],['GetUiObject',25,2]]);
 put(step,5,tag(object(stepView)));put(step,9,tag(system));
 put(self,63,tag(tabs));put(self,57,tag(bar));put(bar,65,tag(items));put(gamma,5,tag(object(viewClass)));put(gamma,9,tag(system));put(self,9,tag(system));
 tabs.add(0x40).readPointer().writePointer(tag(object(presetClass)));
 const constants=alloc(80),code=alloc(PROFILE.createDataWords.length*4),fn=alloc(128),sig=alloc(16);
 constants.add(5*8).writePointer(type(klass('Element')));
 descriptor(settingsClass,20).add(0x50).writePointer(constants);
 PROFILE.createDataWords.forEach((w,i)=>code.add(i*4).writeU32(w));sig.writeU32(name('CreateData'));
 fn.add(0x40).writePointer(sig);fn.add(0x50).writePointer(constants);fn.add(0x58).writeU32(10);fn.add(0x60).writePointer(code);fn.add(0x68).writeU32(PROFILE.createDataWords.length);
 function vm(p,arg=ptr(0)){const v=alloc(32),args=alloc(16);args.writePointer(tag(p));args.add(8).writePointer(arg);v.add(0x18).writePointer(args);return v;}
 const future=scenario.startsWith('future-');
 if(future){
   enhancedMenuSections.push({module:'future',category:'category',rows:[
     {key:'EnhancedFuture',kind:'slider',label:'zoomLabel',help:'zoomDesc'}
   ]});
 }
 let featureStates=scenario==='features'?{wheel_mouse:'active',skip_startup_logos:'inactive',map:'pending',general_improvements:'error',vehicle:'active',steering_wheel_improvements:'active'}:null;
 const reverseChanges=[],searchChanges=[],freezeChanges=[],diffChanges=[],callbacks={},menu=makeEnhancedSettingsMenu(PROFILE,(_f,_s,cb,c,m)=>{const key=c+'.'+m,previous=callbacks[key];callbacks[key]=(...args)=>{if(previous)previous(...args);cb(...args);};return {detach(){}};},{getFeatureStates:()=>featureStates,modules:{general_improvements:scenario!=='no-general',map:!['no-map','both-off'].includes(scenario),vehicle:!['no-vehicle','both-off'].includes(scenario),future:scenario==='future-on'},onReverseChange:value=>reverseChanges.push(value),onSearchChange:value=>searchChanges.push(value),onFreezeTimeChange:value=>freezeChanges.push(value),onDiffLockChange:value=>diffChanges.push(value)});
 menu.start(ptr(0),slot);
 const visit=()=>callbacks['UiSettingsController.CreateData'](vm(self),fn);
 const capture=()=>{callbacks['UiOneSettingSliderGammaController.GetCurrentValue'](vm(gamma),fn);callbacks['UiOneSettingStepperController.InitContent']?.(vm(step),fn);};
 visit();const waiting=menu.status();capture();
 if(scenario==='body')code.add(8).writeU32(0);
 if(scenario==='tabs'){tabs.add(0x48).writeU32(8);items.add(0x48).writeU32(8);tabs.add(0x40).readPointer().add(56).writePointer(tag(object(presetClass)));}
 visit();const installed=menu.status(),replacement=fn.add(0x60).readPointer(),newConstants=fn.add(0x50).readPointer(),count=fn.add(0x68).readU32();
 if(scenario==='body'||scenario==='tabs')return {waiting,installed,untouched:replacement.equals(code)};
 const delta=count-PROFILE.createDataWords.length;
 const branches=PROFILE.createDataWords.slice(1).every((w,i)=>{
  const expected=[22,23,24,25,26].includes(w&255)?(w+delta*256)>>>0:w;
  return replacement.add((delta+1+i)*4).readU32()===expected;
 });
 const readText=v=>{const p=untag(v);return p.add(16).readPointer().readUtf8String(p.add(8).readU32());};
 function strings(){
   const result={};
   for(let i=10;i<fn.add(0x58).readU32();i++){
     const v=newConstants.add(i*8).readPointer();
     if(v.shr(48).toUInt32()===16)result[readText(v)]=v;
   }
   return result;
 }
 const en=strings(),title=en.ENHANCED,label=en['Zoom sensitivity'],panningLabel=en['Panning sensitivity'];
 if(scenario==='freeze'){
   const control=object(onOff);put(control,39,en['Freeze game time']);
   for(const value of [0,1,1,0])callbacks['UiOneSettingStepperOnOff.UpdateStatus'](vm(control,ptr(value?'0x2000000000001':'0x2000000000000')));
   menu.stop();return {freezeChanges,searchChanges,reverseChanges};
 }
 if(scenario==='difflock'){
   const control=object(onOff);put(control,39,en['Keep diff lock through neutral']);
   for(const value of [0,1,1,0])callbacks['UiOneSettingStepperOnOff.UpdateStatus'](vm(control,ptr(value?'0x2000000000001':'0x2000000000000')));
   menu.stop();return {diffChanges,searchChanges,reverseChanges,freezeChanges};
 }
 if(scenario==='search'){
   const control=object(onOff);put(control,39,en['Truck Storage search']);
   for(const value of [1,1,0])callbacks['UiOneSettingStepperOnOff.UpdateStatus'](vm(control,ptr(value?'0x20000d62d1c01':'0x20000d62d1c00')));
   menu.stop();return {searchChanges,reverseChanges};
 }
 if(scenario==='reverse'){
   const control=object(onOff);put(control,39,en['Automatic reverse']);
   for(const value of [0,0,1])callbacks['UiOneSettingStepperOnOff.UpdateStatus'](vm(control,ptr(value?'0x2000000000001':'0x2000000000000')));
   menu.stop();return {reverseChanges};
 }
 const localeFn=descriptor(settingsClass,33),localeCode=alloc(60);
 const originalLocale=[0x80000101,0x80000107,0x80000007,0x80000104,0x80000006,0x8000210e,0x80000002,
   0x80000101,0x80000107,0x80000007,0x8000390a,0x80000104,0x8000210d,0x80000002,0x80000213];
 originalLocale.forEach((w,i)=>localeCode.add(4*i).writeU32(w));localeFn.add(0x60).writePointer(localeCode);localeFn.add(0x68).writeU32(15);
 function locale(row,value){
   const s=alloc(96),len=encodeURIComponent(value).replace(/%[A-F0-9]{2}/gi,'x').length;
   s.add(8).writeU32(len);s.add(12).writeU32(1);s.add(16).writeUtf8String(value);
   const args=vm(row,s.or('0x10000000000000'));
   if(row.equals(self))callbacks['UiSettingsController.SetForLocale'](args,localeFn);
   else callbacks['ComponentUiControllerBase.SetForLocale'](args);
 }
 if(future || ['locales','no-map','no-vehicle','both-off','no-general'].includes(scenario)){
   const skip={},dimmed=[],mouseBlocked=[];
   let key;
   for(let i=0;i<delta;i++){
     const word=replacement.add(4*i).readU32(),op=word&255,arg=(word>>>8)-0x800000;
     if(op===6){
       const v=newConstants.add(arg*8).readPointer();
       if(v.shr(48).toUInt32()===16 && /^Enhanced(About|Zoom|Panning|KeepNorthUp|AutomaticReverse|KeepDiffLock|TruckStorageSearch|FreezeGameTime|Future|Feature_[a-z_]+)$/.test(readText(v)))key=readText(v);
     }
     if(op===60 && arg===5 && (replacement.add((i-2)*4).readU32()&255)===5)
       skip[key]=replacement.add((i-2)*4).readU32()===0x80000105;
     if(op===60 && arg===25)dimmed.push(key);
     if(op===60 && (arg===22 || arg===23)){if(!key?.startsWith('EnhancedFeature_'))mouseBlocked.push([key,arg]);};
   }
   if(future){menu.stop();enhancedMenuSections.pop();return {skip,dimmed,mouseBlocked};}
   function displayedStrings(){
     const words=fn.add(0x60).readPointer(),prefixLength=fn.add(0x68).readU32()-PROFILE.createDataWords.length+1;
     const result=new Set();
     for(let i=0;i<prefixLength;i++){
       const word=words.add(i*4).readU32();
       if((word&255)!==6)continue;
       const v=newConstants.add(((word>>>8)-0x800000)*8).readPointer();
       if(v.shr(48).toUInt32()===16)result.add(readText(v));
     }
     return [...result];
   }
   const usedEn=displayedStrings(),info=object(sliderClass);put(info,39,en['Why am I seeing this?']);
   locale(info,'FR_ca');const fr=strings(),usedFr=displayedStrings();
   locale(info,'en-US');const explicitEnglish=strings();
   locale(info,'français');
   const slider=object(sliderClass),pan=object(sliderClass);
   for(const [row,caption] of [[slider,'Sensibilité du zoom'],[pan,'Sensibilité de rotation']]){
     put(row,39,fr[caption]);put(row,5,tag(object(viewClass)));
   }
   if(scenario==='locales'){
     const getter=alloc(128),body=alloc(PROFILE.getterWords.length*4);
     PROFILE.getterWords.forEach((w,i)=>body.add(i*4).writeU32(w));
     getter.add(0x60).writePointer(body);getter.add(0x68).writeU32(PROFILE.getterWords.length);
     callbacks['UiOneSettingSliderController.GetCurrentValue'](vm(slider),getter);
     callbacks['UiOneSettingSliderController.GetCurrentValue'](vm(pan),getter);
   }
   const enhanced=object(presetClass);put(enhanced,6,fr['ENHANCED']);
   tabs.add(0x40).readPointer().add(56).writePointer(tag(enhanced));tabs.add(0x48).writeU32(8);items.add(0x48).writeU32(8);
   locale(self,'de-DE');const fallback=strings();
   const redraw=localeFn.add(0x60).readPointer(),redrawsScreen=!redraw.equals(localeCode)&&redraw.add(17*4).readU32()===0x8000180d;
   visit();
   const refreshed=!fn.add(0x60).readPointer().equals(replacement)&&!fn.add(0x60).readPointer().equals(code);
   const usedRefresh=displayedStrings();
   put(enhanced,6,title);visit();const restored=fn.add(0x60).readPointer().equals(code);
   menu.stop();return {skip,dimmed,usedEn,usedFr,usedRefresh,en:Object.keys(en),fr:Object.keys(fr),explicitEnglish:Object.keys(explicitEnglish),fallback:Object.keys(fallback),refreshed,restored,redrawsScreen,localeRestored:localeFn.add(0x60).readPointer().equals(localeCode),
     zoom:slider.add(0x30+55*8).readFloat(),pan:pan.add(0x30+55*8).readFloat(),status:menu.status()};
 }
 if(scenario==='features'){
   function values(){
     const words=fn.add(0x60).readPointer(),length=fn.add(0x68).readU32()-PROFILE.createDataWords.length+1,result=[],colors=[];
     for(let i=1;i<length;i++){
       if((words.add(i*4).readU32()&255)===66 && (words.add((i-2)*4).readU32()&255)===6){
         const v=newConstants.add(((words.add((i-2)*4).readU32()>>>8)-0x800000)*8).readPointer();
         if(v.shr(48).toUInt32()===16 && /^(Active|Inactive|Pending|Error|Actif|Inactif|En attente|Erreur)$/.test(readText(v)))result.push(readText(v));
       }
       if(words.add(i*4).readU32()===0x8000233c){
         // SET color consumes an integer constant followed by the receiver expression.
         for(let j=i-1;j>=Math.max(0,i-20);j--){const w=words.add(j*4).readU32();if((w&255)===6){colors.push(newConstants.add(((w>>>8)-0x800000)*8).readPointer().and('0xffffffff').toUInt32());break;}}
       }
     }
     return {result,colors};
   }
   const first=values();
   const enhanced=object(presetClass);put(enhanced,6,title);tabs.add(0x40).readPointer().add(56).writePointer(tag(enhanced));tabs.add(0x48).writeU32(8);items.add(0x48).writeU32(8);
   visit();
   const pulseFn=alloc(128),pulseCode=alloc(PROFILE.featurePulseWords.length*4);
   PROFILE.featurePulseWords.forEach((w,i)=>pulseCode.add(i*4).writeU32(w));pulseFn.add(0x60).writePointer(pulseCode);pulseFn.add(0x68).writeU32(PROFILE.featurePulseWords.length);
   featureStates.steering_wheel_improvements='error';
   callbacks['UiSettingsController.HandleInputScreenUpdate'](vm(self),pulseFn);
   const pulsed=!pulseFn.add(0x60).readPointer().equals(pulseCode);
   visit();const changed=values();
   callbacks['UiSettingsController.HandleInputScreenUpdate'](vm(self),pulseFn);
   const pulseRestored=pulseFn.add(0x60).readPointer().equals(pulseCode);
   locale(self,'fr');visit();const french=values();
   menu.stop();return {first,changed,french,pulsed,pulseRestored,fault:menu.status().fault,arena:installed.arenaBytes,reverseChanges};
 }
 if(scenario==='north'){
   locale(self,'french');
   const row=object(onOff);put(row,39,strings()['Garder le nord en haut']);
   const cc=klass('MinimapCameraController',[['rotation',31,5],['UpdateImpl',91,2]]);
   descriptor(cc,31).add(0x50).writeU32(26);
   const camera=object(cc),rotation=camera.add(0x30+26*8),update=descriptor(cc,91),words=alloc(PROFILE.mapUpdateWords.length*4);
   PROFILE.mapUpdateWords.forEach((w,i)=>words.add(i*4).writeU32(w));
   update.add(0x48).writePointer(cc);update.add(0x60).writePointer(words);update.add(0x68).writeU32(PROFILE.mapUpdateWords.length);
   rotation.writePointer(ptr('0x3000000000000'));rotation.writeFloat(-278.7);
   const frame=()=>callbacks['MinimapCameraController.UpdateImpl'](vm(camera),update);
   // The live stepper reuses the comparison slot; OFF has nonzero padding.
   const change=(p,v)=>callbacks['UiOneSettingStepperOnOff.UpdateStatus'](vm(p,ptr(v?'0x20000d62d1c01':'0x20000d62d1c00')));
   change(step,true);frame();const free=rotation.readFloat();change(row,true);frame();const aligned=rotation.readFloat();
   rotation.writeFloat(12);frame();const locked=rotation.readFloat();change(row,false);rotation.writeFloat(27);frame();
   menu.stop();return {free,aligned,locked,unlocked:rotation.readFloat(),state:menu.status()};
 }
 const slider=object(sliderClass),sliderView=object(viewClass);put(slider,39,label);put(slider,5,tag(sliderView));
 callbacks['UiOneSettingSliderController.GetCurrentValue'](vm(slider));
 const boundValue=slider.add(0x30+55*8).readFloat(),boundFormat=sliderView.add(0x30+41*8).readPointer().toString();
 const pan=object(sliderClass),panView=object(viewClass);put(pan,39,panningLabel);put(pan,5,tag(panView));
 const getter=alloc(128),getterCode=alloc(PROFILE.getterWords.length*4);
 PROFILE.getterWords.forEach((w,i)=>getterCode.add(i*4).writeU32(w));getter.add(0x60).writePointer(getterCode);getter.add(0x68).writeU32(PROFILE.getterWords.length);
 callbacks['UiOneSettingSliderController.GetCurrentValue'](vm(pan),getter);
 const panValue=pan.add(0x30+55*8).readFloat(),panStatus=menu.status().panningSensitivity;
 callbacks['UiOneSettingSliderController.GetCurrentValue'](vm(slider),getter);
 const separate=slider.add(0x30+55*8).readFloat()===50&&getter.add(0x60).readPointer().equals(getterCode)&&!panStatus.fault;

 if(scenario==='foreign'){
  replacement.writeU32(0);let rejected=false;try{menu.stop();}catch(_){rejected=true;}
  return {rejected,preserved:fn.add(0x60).readPointer().equals(replacement)};
 }
 // Model native construction completing: the VM now owns the eighth preset.
 const enhanced=object(presetClass);put(enhanced,6,title);tabs.add(0x40).readPointer().add(56).writePointer(tag(enhanced));tabs.add(0x48).writeU32(8);items.add(0x48).writeU32(8);
 visit();const repeat=menu.status(),restored=fn.add(0x60).readPointer().equals(code)&&fn.add(0x50).readPointer().equals(constants);
 // Model a recreated Settings controller using the same class method.
 callbacks['UiSettingsController.InitContent']();tabs.add(0x48).writeU32(7);items.add(0x48).writeU32(7);visit();const resetWait=menu.status();capture();visit();const recreated=menu.status();
 menu.stop();return {waiting,installed,branches,boundValue,boundFormat,panValue,separate,repeat,restored,resetWait,recreated,stopped:menu.status(),finalRestore:fn.add(0x60).readPointer().equals(code)};
};
'''


class SettingsMenuTests(unittest.TestCase):
    def setUp(self):
        self.device = NativeDevice()
        self.pid = self.device.spawn(None)
        source = 'const PROFILE=' + (ROOT/'src/settings-profile.json').read_text() + ';\n'
        source += (ROOT/'src/map_zoom.js').read_text(encoding='utf-8')
        source += (ROOT/'src/map_panning.js').read_text(encoding='utf-8')
        source += (ROOT/'src/settings_menu.js').read_text(encoding='utf-8') + FIXTURE
        self.script = self.device.create_script(source)
        self.script.load()

    def tearDown(self):
        self.script.unload()
        self.device.kill(self.pid)

    def test_feature_states_refresh_localize_and_keep_read_only_controls(self):
        result = self.script.exports_sync.run('features')
        self.assertIsNone(result['fault'])
        self.assertEqual(result['first']['result'], ['Active','Inactive','Pending','Error','Active','Active'])
        self.assertEqual(result['changed']['result'][-1], 'Error')
        self.assertEqual(result['french']['result'], ['Actif','Inactif','En attente','Erreur','Actif','Erreur'])
        self.assertEqual(result['first']['colors'], [0xff66dd88,0xffff6666,0xffffcc66,0xffff6666,0xff66dd88,0xff66dd88])
        self.assertTrue(result['pulsed'] and result['pulseRestored'])
        self.assertLess(result['arena'], 65536)
        self.assertEqual(result['reverseChanges'], [])

    def test_localized_north_toggle_locks_only_its_own_camera_setting(self):
        result = self.script.exports_sync.run('north')
        self.assertAlmostEqual(result['free'], -278.7, places=3)
        self.assertEqual((result['aligned'], result['locked'], result['unlocked']), (0, 0, 27))
        self.assertIsNone(result['state']['keepNorthUp']['fault'])

    def test_lifecycle_branch_relocation_and_utf8(self):
        r = self.script.exports_sync.run('normal')
        self.assertEqual(r['waiting']['status'], 'waiting-for-controls')
        self.assertIsNone(r['installed']['fault'], r)
        self.assertEqual(r['installed']['installations'], 1)
        self.assertTrue(r['branches'])
        self.assertEqual(r['panValue'], 50)
        self.assertTrue(r['separate'])
        self.assertEqual(r['boundValue'], 50)
        self.assertEqual(r['boundFormat'], '0x1000000000002')
        self.assertEqual(r['repeat']['installations'], 1)
        self.assertTrue(r['restored'])
        self.assertEqual(r['resetWait']['status'], 'waiting-for-controls')
        self.assertEqual(r['recreated']['installations'], 2)
        self.assertEqual(r['recreated']['arenaBytes'], r['installed']['arenaBytes'])
        self.assertTrue(r['finalRestore'])
        self.assertFalse(r['stopped']['running'])

    def test_every_visible_string_follows_the_game_locale(self):
        for scenario in ('locales', 'no-map', 'no-vehicle', 'both-off', 'no-general'):
            with self.subTest(scenario=scenario):
                result = self.script.exports_sync.run(scenario)
                english, french = set(result['en']), set(result['fr'])
                self.assertEqual(english, set(result['explicitEnglish']))
                self.assertEqual(english, set(result['fallback']))
                self.assertIn('ENHANCED', english & french)
                self.assertTrue({'MAP', 'Why am I seeing this?', 'Zoom sensitivity',
                                 'Panning sensitivity', 'Keep North Up', 'Off', 'On'} <= english - french)
                self.assertTrue({'CARTE', 'Pourquoi cet onglet ?', 'Sensibilité du zoom',
                                 'Sensibilité de rotation', 'Garder le nord en haut', 'Désactivé', 'Activé'} <= french - english)
                for actual, expected in [('usedEn', english - french), ('usedFr', french - english),
                                         ('usedRefresh', english - french)]:
                    # Status/help constants include all four states; only the selected states render.
                    status_keys = {'Active','Inactive','Pending','Error','Actif','Inactif','En attente','Erreur'}
                    conditional = {text for text in expected if text in status_keys or
                                   text.startswith(('Disabled in the installer.', 'Selected in the installer.',
                                   'Initialized successfully,', 'At least one correction', 'Désactivé dans l’installateur.',
                                   'Sélectionné dans l’installateur.', 'Initialisé correctement,', 'Au moins un correctif'))}
                    self.assertTrue(expected - conditional <= set(result[actual]))
                disabled = {'EnhancedFreezeGameTime'} if scenario == 'no-general' else set()
                if scenario in ('no-map', 'both-off'):
                    disabled.update(('EnhancedZoom', 'EnhancedPanning', 'EnhancedKeepNorthUp'))
                if scenario in ('no-vehicle', 'both-off'):
                    disabled.update(['EnhancedAutomaticReverse','EnhancedKeepDiffLock','EnhancedTruckStorageSearch'])
                self.assertEqual({key for key, skip in result['skip'].items() if skip}, disabled)
                self.assertEqual(set(result['dimmed']), disabled)
                self.assertEqual(len(english - french), 36)
                self.assertEqual(len(french - english), 36)
                for texts, extracts in [(english, ('four times slower', 'fifty times slower', 'freely', 'in the installer')),
                                        (french, ('quatre fois plus lent', 'cinquante fois plus lentement', 'librement', 'dans l’installateur'))]:
                    for extract in extracts:
                        self.assertTrue(any(extract in text for text in texts), extract)
                self.assertIsNone(result['status']['fault'])
                self.assertTrue(result['refreshed'] and result['restored'])
                self.assertTrue(result['redrawsScreen'] and result['localeRestored'])
                if scenario == 'locales':
                    self.assertEqual((result['zoom'], result['pan']), (50, 50))

    def test_new_module_inherits_row_access_from_its_installer_flag(self):
        key = 'EnhancedFuture'
        for enabled in (False, True):
            state = self.script.exports_sync.run('future-on' if enabled else 'future-off')
            self.assertEqual(state['skip'][key], not enabled)
            self.assertEqual(state['dimmed'], [] if enabled else [key])
            self.assertEqual(state['mouseBlocked'], [] if enabled else [[key, 22], [key, 23]])

    def test_freeze_toggle_defaults_off_and_changes_only_its_preference(self):
        result = self.script.exports_sync.run('freeze')
        self.assertEqual(result['freezeChanges'], [True, False])
        self.assertEqual(result['searchChanges'], [])
        self.assertEqual(result['reverseChanges'], [])

    def test_diff_lock_toggle_defaults_off_and_changes_only_its_preference(self):
        result = self.script.exports_sync.run('difflock')
        self.assertEqual(result['diffChanges'], [True, False])
        self.assertEqual(result['searchChanges'], [])
        self.assertEqual(result['reverseChanges'], [])
        self.assertEqual(result['freezeChanges'], [])

    def test_search_toggle_saves_transitions_without_changing_reverse(self):
        result = self.script.exports_sync.run('search')
        self.assertEqual(result['searchChanges'], [True, False])
        self.assertEqual(result['reverseChanges'], [])

    def test_vehicle_toggle_applies_each_transition_once(self):
        self.assertEqual(self.script.exports_sync.run('reverse')['reverseChanges'], [False, True])

    def test_changed_bytecode_is_left_untouched(self):
        r = self.script.exports_sync.run('body')
        self.assertTrue(r['untouched'])
        self.assertIn('bytecode mismatch', r['installed']['fault'])

    def test_foreign_eighth_tab_is_not_claimed(self):
        r = self.script.exports_sync.run('tabs')
        self.assertTrue(r['untouched'])
        self.assertIn('Foreign eighth', r['installed']['fault'])

    def test_foreign_bytecode_is_not_overwritten_during_restore(self):
        r = self.script.exports_sync.run('foreign')
        self.assertTrue(r['rejected'])
        self.assertTrue(r['preserved'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
