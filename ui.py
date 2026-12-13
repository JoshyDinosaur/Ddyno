"""HTML for ddyno pages. Plain strings, no build step.

One visual language for every page: dark surface, row-based lists, right-aligned tabular numbers,
tinted change pills, hairline borders. Tokens live in :root. Pages only read the existing API."""
import json

import schemes

FIGJS = r"""/* Sideline: Stardew-inspired pixel vignettes, one per current league leader.
   Generic football players (full pads, helmet, jersey number) and coaches in varied environments. */
const Sideline=(()=>{
  const NS='http://www.w3.org/2000/svg';
  const S=(n,at)=>{const e=document.createElementNS(NS,n);for(const k in at)e.setAttribute(k,at[k]);return e};
  /* team: [jersey, trim, helmet, pants] */
  const TEAM={ARI:['#97233f','#ffffff','#ffffff','#ffffff'],ATL:['#101820','#a71930','#101820','#ffffff'],BAL:['#241773','#9e7c0c','#16101f','#ffffff'],BUF:['#00338d','#c60c30','#ffffff','#ffffff'],
    CAR:['#101820','#0085ca','#bfc0bf','#bfc0bf'],CHI:['#0b162a','#c83803','#0b162a','#ffffff'],CIN:['#101820','#fb4f14','#fb4f14','#ffffff'],CLE:['#311d00','#ff3c00','#ff3c00','#ffffff'],
    DAL:['#003594','#869397','#869397','#869397'],DEN:['#fb4f14','#002244','#002244','#ffffff'],DET:['#0076b6','#b0b7bc','#b0b7bc','#b0b7bc'],GB:['#203731','#ffb612','#ffb612','#ffb612'],
    HOU:['#03202f','#a71930','#03202f','#ffffff'],IND:['#002c5f','#ffffff','#ffffff','#ffffff'],JAX:['#006778','#d7a22a','#101820','#ffffff'],KC:['#e31837','#ffb81c','#e31837','#ffffff'],
    LV:['#101820','#a5acaf','#a5acaf','#a5acaf'],LAC:['#0080c6','#ffc20e','#ffffff','#ffc20e'],LA:['#003594','#ffd100','#003594','#ffd100'],MIA:['#008e97','#fc4c02','#ffffff','#ffffff'],
    MIN:['#4f2683','#ffc62f','#4f2683','#ffffff'],NE:['#002244','#c60c30','#b0b7bc','#b0b7bc'],NO:['#101820','#d3bc8d','#d3bc8d','#d3bc8d'],NYG:['#0b2265','#a71930','#0b2265','#a5acaf'],
    NYJ:['#125740','#ffffff','#125740','#ffffff'],PHI:['#004c54','#a5acaf','#004c54','#ffffff'],PIT:['#101820','#ffb612','#101820','#ffb612'],SF:['#aa0000','#b3995d','#b3995d','#b3995d'],
    SEA:['#002244','#69be28','#002244','#a5acaf'],TB:['#d50a0a','#ff7900','#5a544d','#5a544d'],TEN:['#0c2340','#4b92db','#0c2340','#ffffff'],WAS:['#5a1414','#ffb612','#5a1414','#ffb612']};
  const rgb=h=>[parseInt(h.slice(1,3),16),parseInt(h.slice(3,5),16),parseInt(h.slice(5,7),16)];
  const hex=a=>'#'+a.map(v=>Math.max(0,Math.min(255,Math.round(v))).toString(16).padStart(2,'0')).join('');
  /* Stardew hue-shifting: warm sunlight highlights, rich plum/espresso shadows */
  const mix=(a,b,t)=>{const A=rgb(a),B=rgb(b);return hex([A[0]+(B[0]-A[0])*t,A[1]+(B[1]-A[1])*t,A[2]+(B[2]-A[2])*t])};
  const luma=h=>{const c=rgb(h);return .299*c[0]+.587*c[1]+.114*c[2]};
  const hash=s=>{let h=0;for(let i=0;i<s.length;i++)h=(h*31+s.charCodeAt(i))|0;return Math.abs(h)};
  const R=(g,x,y,w,h,f,op)=>{const at={x,y,width:w,height:h,fill:f};if(op!=null)at.opacity=op;g.appendChild(S('rect',at))};
  const paint=(g,rows,x0,y0,pal)=>rows.forEach((r,y)=>{let x=0;while(x<r.length){const c=r[x];if(c==='.'){x++;continue}
    let n=1;while(r[x+n]===c)n++;R(g,x0+x,y0+y,n,1,pal[c]||'#f0f');x+=n}});

  /* 3x5 pixel digits for jersey chest numbers */
  const DIG={
    0:['111','101','101','101','111'],1:['010','110','010','010','111'],2:['111','001','111','100','111'],
    3:['111','001','111','001','111'],4:['101','101','111','001','001'],5:['111','100','111','001','111'],
    6:['111','100','111','101','111'],7:['111','001','001','010','010'],8:['111','101','111','101','111'],
    9:['111','101','111','001','111']
  };
  const drawNum=(g,num,x0,y0,col)=>{
    const ds=String(num||'').replace(/\D/g,'').slice(0,2);if(!ds)return;
    const sx=ds.length===1?x0+7:x0+5;
    for(let k=0;k<ds.length;k++){const bm=DIG[ds[k]];if(!bm)continue;
      bm.forEach((row,ry)=>{for(let rx=0;rx<3;rx++)if(row[rx]==='1')R(g,sx+k*4+rx,y0+ry,1,1,col)})}
  };

  /* 17x22 football player in full equipment (helmet, facemask, bulky shoulder pads, pants, knee pads, cleats) */
  const PLAYER=[
    "....OOOOOOOOO....",
    "...OIIHHSHHDDO...",
    "..OIIHHHSHHHDDO..",
    "..OHHHHHSHHHDDO..",
    "..OHHKEKKKEKDDO..",
    "..OHMKMKMKMKMDO..",
    "...OOMMMMMMMOO...",
    "..OOOOOWWWOOOOO..",
    "OLTLLJJJJJJJYYTYO",
    "OJTOJJJJJJJJYOTYO",
    "OJJOJJJJJJJJYOYYO",
    "OKKOJJJJJJJJYOKKO",
    "OGGOJJJJJJJJYOGGO",
    ".OOOJJJJJJJJYOOO.",
    "...OJJJJJJJJYO...",
    "...OTTTTTTTTTO...",
    "...OTPPPPPRRTO...",
    "...OPQQPOPQQRO...",
    "....OPPO.OPRO....",
    "....OTTO.OTTO....",
    "....OWWO.OWWO....",
    "...OCCCO.OCCCO..."
  ];
  const PLAYER_SIT=[
    ...PLAYER.slice(0,16),
    "...OTPPPPPRRTO...",
    "..OQPPO...OPQRO..",
    "..OTTO.....OTTO..",
    "..OWWO.....OWWO..",
    ".OCCCO.....OCCCO.",
    "................."
  ];
  /* 17x22 Stardew-style coaches (cap or hair, headset, warm rosy cheeks, quarter-zip, khakis) */
  const COACH_CAP=[
    "....OOOOOOOOO....",
    "...OJJJTTTJJYO...",
    "...OJJJJJJJYYO...",
    "..OOTTTTTTTTTOO..",
    "..EOKKKKKKKKKOE..",
    "..EOKKEKKKEKKOE..",
    "..EOKcKKKKKcKOE..",
    "...OKKKKKKKKMO...",
    "....OOKKKKMMO....",
    "..OOOJJWWWYYOOO..",
    ".OJJJJJTWTJJJYYO.",
    ".OJJOJJJTJJYOYYO.",
    ".OKKOJJJTJJYOKKO.",
    ".OKKOJJJJJJYOKKO.",
    "..OO.OJJJJYO.OO..",
    "....OQQQQQQZO....",
    "....OQQQQQQZO....",
    "....OQQQOQQZO....",
    "....OQQO.OQZO....",
    "....OQQO.OQZO....",
    "....OWWO.OWWO....",
    "...OCCCO.OCCCO..."
  ];
  const COACH_HAIR=[
    "....OOOOOOOOO....",
    "...OhiihhhhhdO...",
    "..OhihhhhhhhddO..",
    "..EOhhhhhhhhdOE..",
    "..EOKKKKKKKKKOE..",
    "..EOKKEKKKEKKOE..",
    "..EOKcKKKKKcKOE..",
    "...OKKKKKKKKMO...",
    "....OOKKKKMMO....",
    ...COACH_CAP.slice(9)
  ];

  const BALL=['.OOO.','OBBLO','ODDBO','.OOO.'];
  const BOARD=['OOOOO','OAAAO','OUUUO','OUUUO','OUUUO','OOOOO'];
  const MUG=['OOO.','OWWO','OWWO','OOO.'];
  const STEAM=['.w.','w..','.w.'];
  const HAIR=[['#5c3a21','#7b5132','#3e2514'],['#8f5b2c','#b57941','#663e1c'],['#3a3136','#574b52','#231d21'],['#8c8881','#b3aea6','#66625c']];

  const SCENE_META={
    office:"Coach's office",stadium:'Stadium sideline',film_room:'Film room',tunnel:'Stadium concourse',
    field:'Under the lights',practice:'Practice field',locker_room:'Locker room',sideline_bench:'Sideline bench',gym:'Weight room',tunnel_run:'Stadium tunnel'
  };
  const COACH_SCENES=['office','stadium','film_room','tunnel'];
  const PLAYER_SCENES=['field','practice','locker_room','sideline_bench','gym','tunnel_run'];
  const GROUP_SCENES={
    coach_afc:['office','stadium'],coach_nfc:['film_room','tunnel'],
    qbr:['field','practice'],pass_td:['tunnel_run','sideline_bench'],
    ypc:['field','practice','locker_room'],rec_yds:['field','practice','sideline_bench'],
    rec_td:['tunnel_run','field','locker_room'],sacks:['gym','field'],tackles:['locker_room','practice']
  };

  /* 44x32 Stardew-inspired miniature environments (back + optional foreground overlay) */
  function drawScene(bg,fg,scene,teamCol,trimCol,idx){
    const W=44,H=32;
    if(scene==='office'){
      /* Cozy Stardew cedar-plank coach's office with window, chalkboard, fern, desk & steaming mug */
      R(bg,0,0,W,23,'#b67b4b');
      for(let y=3;y<22;y+=4)R(bg,0,y,W,1,'#9e6338');
      for(let y=0;y<22;y+=4){R(bg,10+(y%8),y,1,3,'#a76b3e');R(bg,29-(y%8),y,1,3,'#a76b3e')}
      R(bg,0,22,W,2,'#6e4124');R(bg,0,24,W,8,'#8c5834');
      /* sunlit window (left) */
      R(bg,2,3,10,9,'#5c341d');R(bg,3,4,8,7,'#88d1ec');R(bg,3,8,8,3,'#bce8f7');
      R(bg,4,5,3,1,'#faf6ea');R(bg,5,4,2,1,'#ffffff');
      R(bg,6,4,1,7,'#734427');R(bg,3,7,8,1,'#734427');
      /* chalkboard with X's and O's (right) */
      R(bg,29,3,13,9,'#6b3e22');R(bg,30,4,11,7,'#2d523c');R(bg,30,10,11,1,'#244331');
      R(bg,32,6,1,1,'#f4f0df');R(bg,34,6,1,1,'#f4f0df');R(bg,33,7,1,1,'#f4f0df');
      R(bg,32,8,1,1,'#f4f0df');R(bg,34,8,1,1,'#f4f0df');
      R(bg,37,6,2,1,'#ffd972');R(bg,39,5,1,2,'#ffd972');R(bg,36,8,3,1,'#f4f0df');
      /* potted Stardew fern (far left) */
      R(bg,2,17,4,5,'#c76b44');R(bg,2,17,4,1,'#db8358');R(bg,3,18,2,4,'#a85432');
      R(bg,1,14,6,3,'#4a9b43');R(bg,2,13,4,2,'#6bc256');R(bg,3,12,2,1,'#8bd96c');
      /* office chair backrest behind coach */
      R(bg,16,13,12,10,'#3b2a26');R(bg,17,14,10,8,'#56403a');R(bg,18,14,8,2,'#6b5149');
      /* Foreground oak desk + open playbook + warm lamp + steaming coffee mug */
      R(fg,7,23,30,9,'#704224');R(fg,8,24,28,2,'#d49a64');R(fg,8,26,28,5,'#a66a3c');
      R(fg,9,27,26,1,'#8f572e');R(fg,10,28,9,2,'#824d27');R(fg,25,28,9,2,'#824d27');
      R(fg,14,29,1,1,'#e6c36a');R(fg,29,29,1,1,'#e6c36a');
      /* open playbook on desk */
      R(fg,17,23,10,3,'#f6f1e1');R(fg,22,23,1,3,'#c9bfa6');
      R(fg,18,24,3,1,'#5282c2');R(fg,24,24,2,1,'#c7584a');
      /* desk lamp (left of desk) */
      R(fg,9,23,3,1,'#4d3b32');R(fg,10,20,1,3,'#7a685c');R(fg,8,19,5,2,'#e8b84b');R(fg,9,21,3,1,'#fff4b8',0.6);
      /* coffee mug + animated steam (right of desk) */
      R(fg,31,21,3,3,'#f4eee0');R(fg,34,22,1,1,'#f4eee0');R(fg,32,21,1,1,'#6e4326');
      const st=S('g',{'class':'px-steam'});st.style.animationDelay=(-idx*.7)+'s';
      R(st,32,19,1,1,'#ffffff',0.8);R(st,31,17,1,1,'#ffffff',0.55);R(st,33,15,1,1,'#ffffff',0.35);
      fg.appendChild(st);
    }else if(scene==='stadium'){
      /* Sunlit Stardew stadium: blue sky, fluffy cloud, bleachers with fans, goalpost, lush grass */
      R(bg,0,0,W,11,'#7bc7e6');R(bg,0,7,W,4,'#a6ddf2');
      R(bg,5,2,7,2,'#ffffff');R(bg,6,1,5,1,'#ffffff');R(bg,26,3,6,2,'#ffffff');R(bg,27,2,4,1,'#ffffff');
      /* bleachers & colorful pixel crowd */
      R(bg,0,10,W,9,'#586375');R(bg,0,11,W,1,'#717e94');R(bg,0,14,W,1,'#717e94');R(bg,0,17,W,2,'#3f4857');
      const fans=['#e05a47','#f2c14e','#55a6e0','#f4f1e6',teamCol,trimCol];
      for(let x=2;x<W-1;x+=3){R(bg,x,10,2,1,fans[(x+idx)%fans.length]);R(bg,x+1,13,2,1,fans[(x*2+idx)%fans.length])}
      /* yellow goalpost upright (right) */
      R(bg,36,3,1,10,'#f2c84b');R(bg,40,3,1,10,'#f2c84b');R(bg,36,12,5,1,'#f2c84b');R(bg,38,13,1,6,'#d9ad38');
      /* sideline wall & Stardew grass turf */
      R(bg,0,19,W,2,teamCol);R(bg,0,19,W,1,mix(teamCol,'#fff4d1',.2));
      R(bg,0,21,W,11,'#58a642');R(bg,0,25,W,1,'#f4f1e6');R(bg,0,30,W,2,'#468c34');
      for(let x=3;x<W;x+=7){R(bg,x,22,1,2,'#74c257');R(bg,x+1,23,1,1,'#74c257');R(bg,x+3,28,2,1,'#499137')}
      /* orange yard marker */
      R(bg,4,21,3,4,'#f07b30');R(bg,5,22,1,2,'#fff6e5');
    }else if(scene==='film_room'){
      /* Cozy dark-wood & slate film room with glowing play-diagram screen & playbook shelf */
      R(bg,0,0,W,23,'#3e3647');R(bg,0,0,W,2,'#5e3e28');
      for(let y=4;y<22;y+=4)R(bg,0,y,W,1,'#342d3d');
      R(bg,0,22,W,2,'#6e4326');R(bg,0,24,W,8,'#8f5b37');
      for(let x=0;x<W;x+=8)R(bg,x,24,1,8,'#784a2b');
      /* glowing projector screen with mini football field & play routes */
      R(bg,3,4,19,13,'#6b4227');R(bg,4,5,17,11,'#1e2924');
      const scr=S('g',{'class':'px-glow'});
      R(scr,5,6,15,9,'#2f6b3e');
      for(let x=8;x<=16;x+=4)R(scr,x,6,1,9,'#458a54');
      R(scr,7,11,1,1,'#fff3b0');R(scr,10,12,1,1,'#fff3b0');R(scr,13,11,1,1,'#fff3b0');
      R(scr,7,8,1,3,'#ffffff');R(scr,8,8,3,1,'#ffffff');R(scr,13,9,4,1,'#ff9472');R(scr,16,8,1,1,'#ff9472');
      bg.appendChild(scr);
      /* bookshelf of playbooks (right) */
      R(bg,33,6,9,16,'#6e4124');R(bg,34,7,7,4,'#4d2c17');R(bg,34,12,7,4,'#4d2c17');R(bg,34,17,7,4,'#4d2c17');
      R(bg,35,8,2,3,teamCol);R(bg,37,8,2,3,'#e0b44c');R(bg,39,9,1,2,'#d95c4a');
      R(bg,35,13,2,3,'#589cd6');R(bg,38,13,2,3,trimCol);R(bg,35,18,3,3,'#78b863');
    }else if(scene==='tunnel'){
      /* Stadium tunnel concourse: warm brick archway, sunlit sky + floodlights, team banner, cooler */
      R(bg,0,0,W,22,'#8a7565');
      for(let y=2;y<22;y+=3){R(bg,0,y,W,1,'#756153');for(let x=(y%6?3:0);x<W;x+=6)R(bg,x,y-2,1,2,'#756153')}
      /* bright arched stadium opening */
      R(bg,13,3,18,19,'#54443a');R(bg,14,4,16,18,'#8ad2ed');R(bg,14,12,16,10,'#b5e5f7');
      R(bg,16,6,2,6,'#525c6b');R(bg,15,5,4,2,'#fff5c2');
      R(bg,26,6,2,6,'#525c6b');R(bg,25,5,4,2,'#fff5c2');
      R(bg,14,17,16,5,'#5aa643');R(bg,14,19,16,1,'#f4f1e6');
      /* team pennant banner on left wall */
      R(bg,3,5,7,9,teamCol);R(bg,3,5,7,1,'#d4a24c');R(bg,4,8,5,2,trimCol);R(bg,3,13,2,1,'#8a7565');R(bg,8,13,2,1,'#8a7565');
      /* concrete concourse floor */
      R(bg,0,22,W,10,'#9e958b');R(bg,0,22,W,1,'#bdb4aa');R(bg,0,30,W,2,'#7d756c');
      /* Gatorade cooler on right */
      R(bg,35,18,6,7,'#eb7228');R(bg,35,17,6,2,'#f7f3e8');R(bg,37,22,2,2,'#3d3530');
    }else if(scene==='field'){
      /* Under the stadium lights: twilight sky, glowing floodlights, Stardew grass, yard lines, pylon */
      R(bg,0,0,W,13,'#273859');R(bg,0,6,W,5,'#39507a');R(bg,0,10,W,3,'#586e96');
      /* two stadium light towers */
      for(const lx of [6,34]){
        R(bg,lx+1,6,2,8,'#434f66');R(bg,lx,2,4,4,'#606e87');
        const gl=S('g',{'class':'px-glow'});R(gl,lx,2,4,3,'#fff4b8');R(gl,lx-1,1,6,5,'#fff4b8',0.22);bg.appendChild(gl);
      }
      /* distant stands & wall */
      R(bg,0,13,W,5,'#323c4f');R(bg,0,18,W,2,teamCol);
      for(let x=2;x<W;x+=4)R(bg,x,14,2,1,(x%8)?'#7a88a3':trimCol);
      /* lush Stardew turf + yard line + orange pylon */
      R(bg,0,20,W,12,'#499439');R(bg,0,20,W,1,'#5cb048');R(bg,0,30,W,2,'#3a7a2d');
      R(bg,0,26,W,1,'#f4f1e6');R(bg,10,20,1,12,'#f4f1e6',0.45);R(bg,33,20,1,12,'#f4f1e6',0.45);
      for(let x=4;x<W;x+=6){R(bg,x,22,1,2,'#62b54c');R(bg,x+2,28,1,1,'#3c802f')}
      R(bg,37,20,3,6,'#ff6e26');R(bg,38,20,1,5,'#ff9a52');
    }else if(scene==='practice'){
      /* Sunny Stardew training camp: sky, clouds, pine treeline, emerald turf, cones & blocking pad */
      R(bg,0,0,W,13,'#79c8ea');R(bg,0,8,W,5,'#aee0f5');
      R(bg,4,2,7,2,'#ffffff');R(bg,6,1,4,1,'#ffffff');R(bg,30,3,6,2,'#ffffff');
      /* classic Stardew pine treeline */
      for(let tx=0;tx<W;tx+=7){
        R(bg,tx+2,9,3,3,'#2f6939');R(bg,tx+1,11,5,4,'#3c7d44');R(bg,tx,14,7,4,'#2f6939');R(bg,tx+3,12,1,2,'#549e56');
      }
      R(bg,0,18,W,2,'#7c6148');R(bg,0,19,W,1,'#a38262');
      /* sunny practice turf */
      R(bg,0,20,W,12,'#64b347');R(bg,0,30,W,2,'#4e9637');
      for(let x=2;x<W;x+=5){R(bg,x,22,1,2,'#82cc5e');R(bg,x+2,27,1,1,'#539c3a')}
      /* orange agility cones (left) */
      R(bg,4,26,4,1,'#d9581a');R(bg,5,24,2,2,'#ff7729');R(bg,5,25,2,1,'#fff4e0');
      R(bg,9,24,3,1,'#d9581a');R(bg,10,22,1,2,'#ff7729');
      /* blue/gold blocking dummy (right) */
      R(bg,35,16,5,11,'#2c4e82');R(bg,36,16,3,10,'#3e69a8');R(bg,35,20,5,2,'#f2c14e');R(bg,34,26,7,2,'#26374d');
    }else if(scene==='locker_room'){
      /* Stardew carpenter-wood locker cubbies with vents, shelf gear, team header & bench */
      R(bg,0,0,W,24,'#a86d3f');R(bg,0,0,W,3,'#6e4124');R(bg,0,3,W,1,teamCol);
      for(const lx of [1,12,23,34]){
        R(bg,lx,4,10,19,'#754526');R(bg,lx+1,5,8,17,'#bf8452');
        R(bg,lx+2,6,6,2,teamCol);R(bg,lx+3,6,4,1,trimCol);
        R(bg,lx+2,10,6,1,'#87522e');R(bg,lx+2,12,6,1,'#87522e');
        R(bg,lx+2,16,6,5,'#9c6438');
      }
      /* towel & mini ball in lockers */
      R(bg,4,17,4,3,'#f5f1e4');R(bg,37,18,3,2,'#9c5528');
      /* tiled/carpet floor + wooden bench */
      R(bg,0,23,W,9,'#4b5363');for(let x=0;x<W;x+=6)R(bg,x,23,1,9,'#3f4654');
      R(bg,4,25,36,2,'#d49b63');R(bg,4,27,36,1,'#8f5931');R(bg,7,28,2,3,'#613a1f');R(bg,35,28,2,3,'#613a1f');
    }else if(scene==='sideline_bench'){
      /* Sideline bench & orange Gatorade jug, stadium crowd behind, lush turf */
      R(bg,0,0,W,12,'#7fc8e6');R(bg,0,7,W,5,'#acdcf0');
      R(bg,0,10,W,7,'#4d5769');
      const fans=['#e05a47','#f2c14e','#55a6e0','#f4f1e6',teamCol,trimCol];
      for(let x=1;x<W-1;x+=3){R(bg,x,11,2,1,fans[(x+idx)%fans.length]);R(bg,x+1,14,2,1,fans[(x+2+idx)%fans.length])}
      R(bg,0,17,W,2,teamCol);R(bg,0,19,W,13,'#58a642');R(bg,0,30,W,2,'#468c34');
      for(let x=3;x<W;x+=7)R(bg,x,28,2,1,'#74c257');
      /* bench behind/under seated player */
      R(bg,10,22,28,2,'#c8cfd6');R(bg,10,24,28,1,'#8e98a3');R(bg,12,25,2,5,'#646e7a');R(bg,34,25,2,5,'#646e7a');
      R(bg,32,22,4,4,'#f6f3e8');/* sideline towel draped on bench */
      /* Gatorade cooler on left */
      R(bg,2,19,7,8,'#eb7228');R(bg,2,18,7,2,'#f7f3e8');R(bg,3,20,5,1,'#ff964f');R(bg,4,24,2,2,'#3b332d');
      R(bg,5,16,2,2,'#e3f2fd');/* cup stack */
    }else if(scene==='gym'){
      /* Training facility / weight room: warm brick wall, window, barbell rack, pennant, rubber mat */
      R(bg,0,0,W,22,'#965744');
      for(let y=2;y<22;y+=3){R(bg,0,y,W,1,'#7d4535');for(let x=(y%6?3:0);x<W;x+=6)R(bg,x,y-2,1,2,'#7d4535')}
      /* high sunlit window (left) */
      R(bg,2,3,11,7,'#573526');R(bg,3,4,9,5,'#9cdaf0');R(bg,7,4,1,5,'#573526');
      /* team pennant (center-left) */
      R(bg,15,2,8,4,teamCol);R(bg,16,3,5,2,trimCol);R(bg,22,2,1,1,'#965744');R(bg,22,5,1,1,'#965744');
      /* barbell squat rack (right) */
      R(bg,31,7,1,16,'#3d434d');R(bg,40,7,1,16,'#3d434d');R(bg,30,11,12,1,'#b8c0cc');
      R(bg,29,9,2,5,'#2a2f38');R(bg,41,9,2,5,'#2a2f38');R(bg,30,10,1,3,teamCol);R(bg,41,10,1,3,teamCol);
      /* gym floor + kettlebell */
      R(bg,0,22,W,10,'#454954');R(bg,0,22,W,1,'#5f6573');
      for(let x=2;x<W;x+=8)R(bg,x,25,2,1,'#535866');
      R(bg,5,24,3,3,'#252930');R(bg,6,23,1,1,'#596170');
    }else{
      /* tunnel_run: dramatic brick & steel stadium tunnel opening onto bright floodlit field + mist */
      R(bg,0,0,W,22,'#4a4146');R(bg,0,0,W,4,'#383136');
      R(bg,8,4,28,18,'#2a2429');R(bg,10,6,24,16,'#3d4a66');R(bg,12,8,20,14,'#6d82ab');
      /* overhead tunnel lamps + team banner */
      R(bg,14,1,16,3,teamCol);R(bg,16,2,12,1,trimCol);
      const gl=S('g',{'class':'px-glow'});
      R(gl,13,6,4,2,'#fff3b0');R(gl,27,6,4,2,'#fff3b0');R(gl,12,8,20,6,'#fff4c2',0.16);
      bg.appendChild(gl);
      /* turf carpet leading out */
      R(bg,0,22,W,10,'#468c36');R(bg,10,22,24,10,'#59a844');R(bg,10,22,1,10,'#f4f1e6');R(bg,33,22,1,10,'#f4f1e6');
      /* animated game-day smoke/sparkle motes */
      const sm=S('g',{'class':'px-steam'});sm.style.animationDelay=(-idx*.8)+'s';
      R(sm,8,20,2,2,'#ffffff',0.4);R(sm,34,19,2,2,'#ffffff',0.4);R(sm,10,16,1,1,'#fff4c2',0.55);R(sm,33,15,1,1,'#fff4c2',0.55);
      fg.appendChild(sm);
    }
  }

  function sprite(role,team,i,opts){
    opts=opts||{};
    const t=TEAM[team]||['#2f6bb8','#f2c14e','#2f6bb8','#f4f1e6'];
    const coach=role==='coach',num=opts.number||'',name=opts.name||'';
    const scene=opts.scene||(coach?COACH_SCENES[i%COACH_SCENES.length]:PLAYER_SCENES[i%PLAYER_SCENES.length]);
    const seated=(coach&&scene==='office')||(!coach&&scene==='sideline_bench');
    const darkOut='#321d18';
    const jersey=t[0],trim=t[1],helm=t[2],pants=t[3];
    const numCol=luma(jersey)>175?(luma(trim)<120?trim:darkOut):'#faf6e8';
    const hair=HAIR[hash(name||team)%HAIR.length];
    const pal={
      O:darkOut,H:helm,I:mix(helm,'#fff8dc',.42),D:mix(helm,'#2a1826',.35),S:trim,
      J:jersey,L:mix(jersey,'#fff6d6',.28),Y:mix(jersey,'#2a1826',.32),T:trim,
      P:pants,R:mix(pants,'#2a1826',.28),Q:mix(pants,'#ffffff',.4),
      K:'#f0be96',c:'#e38b79',E:'#2d1a16',M:'#c6ccd4',V:'#1c2738',v:'#7ab8e8',
      W:'#faf6eb',G:role==='wr'?trim:'#eef1f4',C:'#362826',
      B:'#a85d2e',A:'#8a6f52',U:'#f6f1e1',Q2:'#c9b288',Z:'#a38b62',
      h:hair[0],i:hair[1],d:hair[2]
    };
    if(coach){pal.Q='#cbb48a';pal.Z='#a38c64';pal.E='#2e3138'}
    if(pal.S.toLowerCase()===pal.H.toLowerCase())pal.S=mix(pal.H,'#2a1826',.38);
    if(pal.T.toLowerCase()===pal.J.toLowerCase())pal.T='#faf6eb';

    const svg=S('svg',{viewBox:'0 0 44 32','class':'px',width:88,height:64,'shape-rendering':'crispEdges','aria-hidden':'true'});
    const bg=S('g',{}),fg=S('g',{});
    drawScene(bg,fg,scene,jersey,trim,i);
    svg.appendChild(bg);

    /* ground shadow under standing character */
    const cx=coach&&scene==='film_room'?18:13;
    const cy=seated?(coach?6:7):8;
    if(!seated)R(svg,cx+3,cy+21,11,2,'#1b1214',0.28);

    let base;
    if(coach){
      base=(hash(name+team)%2===0?COACH_CAP:COACH_HAIR).map(r=>r.split(''));
      if(scene==='office')base=base.slice(0,15);/* seated behind desk */
    }else{
      base=(seated?PLAYER_SIT:PLAYER).map(r=>r.split(''));
    }
    const put=(x,y,str)=>{if(!base[y])return;str.split('').forEach((ch,k)=>{if(ch!=='.'&&base[y][x+k]!=null)base[y][x+k]=ch})};

    if(!coach){
      /* Position equipment customization */
      const visor=role==='rush'||role==='rb'||(role==='wr'&&hash(name)%2===0);
      if(visor){put(5,4,'VvVVVVv');put(5,5,'VMVMVMV')}
      if(role==='rush'||role==='tackle'){put(6,7,'DDDDD');put(1,11,'TT');put(14,11,'TT')}
      if(role==='qb'){put(1,11,'WW');put(4,16,'W');put(4,17,'W')}
      if(role==='rb'){put(1,11,'WW');put(14,11,'WW')}
      if(role==='wr'){put(12,16,'W');put(12,17,'W');put(12,18,'W')}
    }else if(scene==='film_room'){
      /* Coach raising left arm to hold pointer toward the film screen */
      put(0,9,'KK');put(1,10,'JJ');put(1,11,'JJ');
    }

    const chG=S('g',{}),legs=S('g',{}),up=S('g',{'class':'px-up'});
    const splitY=seated?base.length:16;
    if(!seated)paint(legs,base.slice(splitY).map(r=>r.join('')),cx,cy+splitY,pal);
    paint(up,base.slice(0,splitY).map(r=>r.join('')),cx,cy,pal);

    /* Real pixel jersey number on player chest */
    if(!coach&&num)drawNum(up,num,cx,cy+9,numCol);

    /* Props & idle animations */
    const ballPal={O:darkOut,B:'#a85d2e',D:'#753c1b',L:'#faf6eb'};
    if(!coach){
      if(role==='qb'||role==='wr'){
        const prop=S('g',{'class':'px-toss'});prop.style.animationDelay=(-i*.9)+'s';
        paint(prop,BALL,cx+14,cy+8,ballPal);up.appendChild(prop);
      }else if(role==='rb'){
        paint(up,BALL,cx+1,cy+11,ballPal);
      }
    }else if(scene==='stadium'){
      const prop=S('g',{'class':'px-tap'});prop.style.animationDelay=(-i*.8)+'s';
      paint(prop,BOARD,cx+12,cy+11,pal);up.appendChild(prop);
    }else if(scene==='tunnel'){
      paint(up,MUG,cx+13,cy+11,{O:darkOut,W:'#f4eee0'});
      R(up,cx+14,cy+11,2,1,'#6e4326');
      const st=S('g',{'class':'px-steam'});st.style.animationDelay=(-i*.6)+'s';
      paint(st,STEAM,cx+13,cy+8,{w:'#e8e0d5'});up.appendChild(st);
    }else if(scene==='film_room'){
      /* Wooden pointer held in hand reaching to the screen */
      const pt=S('g',{'class':'px-tap'});pt.style.animationDelay=(-i*.7)+'s';
      R(pt,cx-4,cy+9,5,1,'#e8c488');R(pt,cx-5,cy+9,1,1,'#ff6b57');
      up.appendChild(pt);
    }

    up.style.animationDuration=(1.35+(i%4)*.19)+'s';
    up.style.animationDelay=(-i*.43)+'s';
    chG.appendChild(legs);chG.appendChild(up);svg.appendChild(chG);
    svg.appendChild(fg);
    return svg;
  }

  const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
  function mount(box,page){
    fetch('/api/leaders?page='+encodeURIComponent(page)).then(r=>r.ok?r.json():Promise.reject()).then(d=>{
      if(!d.groups||!d.groups.length)return;box.replaceChildren();let n=0;
      d.groups.forEach(g=>{const sec=el('section','sl-g');sec.appendChild(el('h2','sl-h',g.title));
        const row=el('div','sl-row');
        const pool=g.role==='coach'?COACH_SCENES:PLAYER_SCENES;
        const picks=GROUP_SCENES[g.id]||pool;
        g.players.forEach((p,pi)=>{
          const idx=n++;
          let sc=picks[pi%picks.length];
          const c=el('figure','sl-p');
          const frame=el('button','sl-scene');frame.type='button';
          const render=()=>{
            frame.replaceChildren(sprite(g.role,p.team,idx,{number:p.number,name:p.name,scene:sc}));
            const loc=SCENE_META[sc]||'';
            const numTag=p.number?' #'+p.number:'';
            c.title=p.name+numTag+' ('+p.team+'): '+p.value+' '+g.unit+(p.detail?', '+p.detail:'')+(loc?' · '+loc:'')+' (click to change scene)';
            frame.setAttribute('aria-label',p.name+', '+loc+'. Click to switch scene.');
          };
          frame.onclick=()=>{sc=pool[(pool.indexOf(sc)+1)%pool.length];render()};
          render();
          c.appendChild(frame);
          const cap=el('figcaption');
          cap.appendChild(el('b',null,p.value));
          cap.appendChild(el('span',null,p.name));
          cap.appendChild(el('small',null,(p.number?'#'+p.number+' · ':'')+p.team));
          c.appendChild(cap);row.appendChild(c);
        });
        sec.appendChild(row);box.appendChild(sec)});
      box.appendChild(el('p','sl-note','League leaders through Week '+d.through_week+'. Click any scene to switch environments.'));
      box.hidden=false;
    }).catch(()=>{});
  }
  return {mount,sprite,TEAM,COACH_SCENES,PLAYER_SCENES};
})();
"""

CSS = """
:root{--bg:#07080A;--card:#0D0F14;--raise:#13161E;--line:#2A303E;--hair:#1D212B;--fg:#F2F4F8;--mute:#8D95A5;
--acc:#2EE6A6;--up:#2EE6A6;--down:#F5653B;--neg:#F5653B;--warn:#E5B85C;--ink:#04111F;
--r:6px;--r-sm:4px;--pad:20px}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 "Instrument Sans",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;-webkit-font-smoothing:antialiased}
a{color:var(--acc)}button{font:inherit;cursor:pointer;color:inherit}
h1,h2,h3,p{margin:0}
.num,.val,.pill,td,th,.big,.kv b{font-family:"JetBrains Mono",ui-monospace,SFMono-Regular,Menlo,monospace;font-variant-numeric:tabular-nums}
:focus-visible{outline:2px solid var(--acc);outline-offset:2px;border-radius:4px}

/* shell */
.top{position:sticky;top:0;z-index:20;display:flex;align-items:center;gap:8px;height:52px;padding:0 12px;
background:#07080A;border-bottom:1px solid var(--hair)}
@media(min-width:640px){.top{padding:0 var(--pad);gap:10px}}
.brand{font-weight:700;font-size:1.08rem;letter-spacing:-.02em;color:var(--fg);text-decoration:none;display:inline-flex;align-items:center;gap:9px;min-height:40px;flex:none}
.brand i{width:4px;height:14px;background:var(--acc);display:block;box-shadow:-6px 3px 0 var(--fg),-12px 6px 0 #646D7E;margin-left:12px}
.crumb{color:var(--mute);font-family:"JetBrains Mono",monospace;font-size:.76rem;letter-spacing:.1em;text-transform:uppercase;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
@media(max-width:539px){.crumb{display:none}}
.crumb:before{content:"/";margin-right:10px;color:var(--line)}
.nav{margin-left:auto;display:inline-flex;align-items:center;gap:2px;flex:none}
.nav a{display:inline-flex;align-items:center;height:52px;padding:0 6px;color:var(--mute);text-decoration:none;font-size:12px;font-weight:600;white-space:nowrap;border-bottom:2px solid transparent}
@media(min-width:540px){.nav{gap:4px}.nav a{padding:0 11px;font-size:.88rem}}
.nav a:hover{color:var(--fg)}
.nav a.on{color:var(--fg);border-bottom-color:var(--acc)}
.wrap{max-width:1200px;margin:0 auto;padding:28px var(--pad) 72px}
.title{font-family:"Barlow Condensed",system-ui,sans-serif;font-size:clamp(2.2rem,6vw,3.1rem);line-height:.98;font-weight:800;letter-spacing:.01em;text-transform:uppercase}
.title span{display:block;color:var(--mute);font-size:.65em;letter-spacing:.03em;margin-top:4px}
.lede{color:var(--mute);margin-top:10px;max-width:60ch}
.eyebrow{color:var(--acc);font-size:.86rem;font-weight:600;margin-bottom:6px}
.card{background:var(--card);border:1px solid var(--hair);border-radius:var(--r)}
.sech{display:flex;justify-content:space-between;align-items:baseline;gap:12px;color:var(--mute);font-size:.86rem;font-weight:600;padding:0 2px 8px}
.pill{display:inline-block;min-width:58px;padding:3px 8px;border-radius:7px;font-size:.86rem;font-weight:600;text-align:right;white-space:nowrap}
.pill.up{background:rgba(63,185,80,.16);color:var(--up)}.pill.dn{background:rgba(248,81,73,.16);color:#ff7b72}
.pill.flat{background:var(--hair);color:var(--mute)}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:46px;padding:0 20px;border-radius:11px;border:0;background:var(--acc);color:var(--ink);font-weight:700;text-decoration:none}
.btn:disabled{opacity:.6}.btn.ghost{background:transparent;border:1px solid var(--line);color:var(--fg);font-weight:600}
.note{color:var(--mute);font-size:.86rem}
.empty{color:var(--mute);padding:28px 4px}
footer{color:var(--mute);font-size:.82rem;margin-top:36px}

/* hub */
.tools{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin:26px 0 22px}
.search{flex:1 1 240px;max-width:380px;height:44px;border-radius:11px;border:1px solid var(--hair);background:var(--card);color:var(--fg);font:inherit;padding:0 14px}
.search::placeholder{color:var(--mute)}
.seg{display:inline-flex;background:var(--card);border:1px solid var(--hair);border-radius:11px;padding:3px;max-width:100%;overflow-x:auto}
.seg button{min-height:38px;padding:0 14px;border:0;border-radius:8px;background:transparent;color:var(--mute);font-weight:600;font-size:.92rem;white-space:nowrap}
.seg button[aria-pressed=true],.seg button[aria-selected=true]{background:var(--raise);color:var(--fg);box-shadow:inset 0 0 0 1px var(--line)}
.hubcols{display:grid;grid-template-columns:minmax(0,1fr);gap:28px}
.group{margin-bottom:26px}
.rows{border-top:1px solid var(--hair)}
.row{display:grid;grid-template-columns:minmax(0,1fr) auto auto;align-items:center;gap:16px;padding:14px 6px;min-height:76px;border-bottom:1px solid var(--hair);color:inherit;text-decoration:none;border-radius:0}
.row:hover,.row.sel{background:linear-gradient(90deg,rgba(88,166,255,.07),transparent 70%)}
.row h3{font-size:1.08rem;font-weight:700;letter-spacing:-.01em}
.row p{color:var(--mute);font-size:.9rem;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.row svg{display:block}
.row .rt{text-align:right;min-width:92px}
.row .val{font-weight:700;font-size:1.08rem;display:block}.row .val small{font-weight:500;color:var(--mute);font-size:.8rem;margin-left:4px}
.row .rt .pill{margin-top:4px}
.panel{display:none}
.kv{display:flex;justify-content:space-between;gap:12px;padding:9px 0;border-bottom:1px solid var(--hair);font-size:.92rem}
.kv:last-child{border-bottom:0}.kv span{color:var(--mute)}.kv b{font-weight:600;white-space:nowrap}
.rank{display:grid;grid-template-columns:minmax(0,1fr) 72px auto;gap:10px;align-items:center;padding:8px 0;font-size:.9rem}
.rank .tr{height:6px;border-radius:3px;background:var(--hair);overflow:hidden}.rank .tr i{display:block;height:100%;background:#484f58;border-radius:3px}
.rank.me{font-weight:700}.rank.me .tr i{background:var(--acc)}
.rank b{font-weight:600;min-width:58px;text-align:right}

/* model page */
.mhead{margin-bottom:22px}
.cols{display:grid;grid-template-columns:minmax(0,1fr);gap:22px}
.inputs{padding:6px 18px 0}
.grp{padding:14px 0;border-bottom:1px solid var(--hair)}.grp:last-of-type{border-bottom:0}
.grp>h2{display:flex;align-items:center;gap:8px;font-size:.86rem;font-weight:700;color:var(--mute);margin-bottom:6px}
.grp>h2 i{width:8px;height:8px;border-radius:50%;background:var(--acc)}.grp.away>h2 i{background:var(--down)}.grp.shared>h2 i{background:var(--mute)}
.f{padding:8px 0}
.fh{display:flex;justify-content:space-between;align-items:center;gap:10px;min-height:44px}
.fh label,.f>label{font-size:.95rem;font-weight:600;line-height:1.25}.fh label small{color:var(--mute);font-weight:400;margin-left:4px}
.num{width:76px;height:42px;flex:none;background:var(--bg);color:var(--fg);border:1px solid var(--line);border-radius:var(--r-sm);padding:0 6px;font:inherit;font-weight:700;text-align:center}
.num:focus{outline:2px solid var(--acc);outline-offset:0}
.f p{color:var(--mute);font-size:.8rem;line-height:1.35;margin-top:2px}
input[type=range]{-webkit-appearance:none;appearance:none;width:100%;height:36px;background:transparent;margin:0;touch-action:pan-y;--c:var(--acc);--p:50%}
.away input[type=range]{--c:var(--down)}
input[type=range]::-webkit-slider-runnable-track{height:6px;border-radius:3px;background:linear-gradient(90deg,var(--c) var(--p),var(--line) var(--p))}
input[type=range]::-moz-range-track{height:6px;border-radius:3px;background:var(--line)}
input[type=range]::-moz-range-progress{height:6px;border-radius:3px;background:var(--c)}
input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:28px;height:28px;border-radius:50%;background:var(--c);border:4px solid var(--card);box-shadow:0 0 0 1px var(--line);margin-top:-11px}
input[type=range]::-moz-range-thumb{width:22px;height:22px;border-radius:50%;background:var(--c);border:4px solid var(--card);box-shadow:0 0 0 1px var(--line)}
.choice{display:flex;gap:4px;background:var(--bg);border:1px solid var(--line);border-radius:11px;padding:3px;margin-top:8px}
.choice button{flex:1;min-height:40px;border:0;border-radius:8px;background:transparent;color:var(--mute);font-weight:600}
.choice button.on{background:var(--acc);color:var(--ink)}
.actions{position:fixed;left:0;right:0;bottom:0;z-index:15;display:flex;align-items:center;gap:12px;padding:10px var(--pad) calc(10px + env(safe-area-inset-bottom));
background:rgba(22,27,34,.9);-webkit-backdrop-filter:blur(16px);backdrop-filter:blur(16px);border-top:1px solid var(--line)}
.actions .mini{flex:1;min-width:0;background:none;border:0;padding:0;text-align:left;min-height:46px}
.actions .mini span{display:block;color:var(--mute);font-size:.76rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.actions .mini b{font-size:1.25rem;font-weight:800;font-variant-numeric:tabular-nums}
#dyno{min-width:118px;font-size:1.05rem}
#reset{padding:0 14px}
body.has-actions .wrap{padding-bottom:120px}
#out{scroll-margin-top:68px;min-width:0}.tabs{margin-bottom:16px}
.pane[hidden]{display:none}
.hero{padding:20px}
.hero .lab{color:var(--mute);font-size:.9rem;font-weight:600}
.big{font-size:clamp(3rem,13vw,4.4rem);font-weight:800;line-height:1;letter-spacing:-.03em;margin:6px 0 2px}
.big small{font-size:1rem;font-weight:500;color:var(--mute);margin-left:8px;letter-spacing:0}
.stale .hero{opacity:.55}.stalemsg{display:none;margin-bottom:12px;padding:10px 14px;border:1px solid var(--line);border-radius:11px;color:var(--mute);font-size:.9rem;background:var(--card)}
.stale .stalemsg{display:block}
.duo{display:flex;justify-content:space-between;align-items:flex-end;gap:12px}.duo .r{text-align:right}
.duo span{display:flex;align-items:center;gap:7px;color:var(--mute);font-size:.9rem;font-weight:600}.duo .r span{justify-content:flex-end}
.duo span i{width:8px;height:8px;border-radius:50%;background:var(--acc)}.duo .r span i{background:var(--down)}
.split{position:relative;height:14px;border-radius:7px;background:var(--down);margin:16px 0 10px}
.split>i{display:block;height:100%;border-radius:7px 0 0 7px;background:var(--acc)}
.split .band{position:absolute;top:-5px;bottom:-5px;border-left:2px solid var(--fg);border-right:2px solid var(--fg);background:rgba(230,237,243,.18);border-radius:2px}
.rng{position:relative;height:38px;margin:20px 0 6px}
.rng .trk{position:absolute;left:0;right:0;top:15px;height:8px;border-radius:4px;background:var(--hair)}
.rng .b95{position:absolute;top:11px;height:16px;border-radius:8px;background:rgba(88,166,255,.25)}
.rng .b80{position:absolute;top:8px;height:22px;border-radius:11px;background:rgba(88,166,255,.6)}
.rng .pt{position:absolute;top:2px;width:4px;height:34px;margin-left:-2px;border-radius:2px;background:#fff}
.rng .tick{position:absolute;top:0;height:38px;border-left:2px dashed var(--mute)}.rng .tick.ln{border-color:var(--warn)}
.ends{display:flex;justify-content:space-between;color:var(--mute);font-size:.8rem;font-variant-numeric:tabular-nums}
.legend{display:grid;grid-template-columns:1fr 1fr;gap:10px 16px;margin-top:14px;font-size:.95rem;font-weight:600;font-variant-numeric:tabular-nums}
.legend span{color:var(--mute);display:block;font-size:.8rem;font-weight:400}
.sw{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:6px}
.lean{margin-top:16px;padding:12px 14px;border-radius:11px;background:var(--raise);border:1px solid var(--line);font-size:.95rem}
.below{display:grid;grid-template-columns:minmax(0,1fr);gap:16px;margin-top:16px}
.blk{padding:18px 20px}.blk h3{font-size:.86rem;color:var(--mute);font-weight:700;margin-bottom:8px}
.blk>p{max-width:64ch}
.drv{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(56px,1fr) auto;gap:12px;align-items:center;padding:10px 0;border-top:1px solid var(--hair);font-size:.93rem;font-weight:600}
.drv .nm small{color:var(--mute);display:block;font-size:.8rem;font-weight:400}
.drv .tr{position:relative;height:8px;background:var(--hair);border-radius:4px}
.drv .tr:before{content:"";position:absolute;left:50%;top:-4px;bottom:-4px;border-left:1px solid var(--mute)}
.drv .tr i{position:absolute;top:0;height:8px;border-radius:4px}
.warnbox{border:1px solid var(--warn);background:rgba(210,153,34,.1);border-radius:11px;padding:12px 14px;margin-top:16px;font-size:.9rem}
.warnbox ul{margin:4px 0 0;padding-left:18px}
.fig{display:grid;grid-template-columns:minmax(0,1fr);gap:12px;padding:18px 0;border-top:1px solid var(--hair)}
.fig:first-child{border-top:0;padding-top:4px}
.fig img{display:block;width:100%;height:auto;border-radius:11px;border:1px solid var(--hair);background:var(--card)}
.fig h3{font-size:1.05rem;font-weight:700;margin-bottom:6px}.fig p{color:var(--fg);font-size:.93rem;max-width:58ch}
.fig .tool{display:inline-block;margin-top:10px;color:var(--mute);font-size:.8rem;border:1px solid var(--line);border-radius:6px;padding:1px 7px}
.about h3{font-size:1.05rem;font-weight:700;color:var(--fg);margin:26px 0 8px}.about h3:first-child{margin-top:0}
.about ul{margin:0;padding-left:20px}.about li{margin:0 0 8px;font-size:.95rem;max-width:68ch}
.about p{max-width:68ch}
.tw{overflow-x:auto;margin:8px 0}
table{width:100%;border-collapse:collapse;font-size:.9rem}th,td{text-align:right;padding:9px 8px;border-bottom:1px solid var(--hair);white-space:nowrap}
th:first-child,td:first-child{text-align:left;white-space:normal;padding-left:0}th{color:var(--mute);font-weight:600;font-size:.8rem}
tr.me td{font-weight:700;color:var(--fg)}tr.me td:first-child{box-shadow:inset 3px 0 0 var(--acc);padding-left:10px}
.roc{display:block;width:100%;max-width:280px;margin:8px 0}
.split .cut{position:absolute;top:-7px;bottom:-7px;width:0;border-left:3px solid var(--fg);margin-left:-1.5px;border-radius:2px}
.callbox{margin-top:18px;padding-top:16px;border-top:1px solid var(--hair)}
.callbox .fh label{font-size:.95rem;font-weight:600}
.call{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;margin:4px 0 8px;font-size:1.05rem;font-weight:700}
.call .pill{font-size:.95rem;min-width:0;padding:4px 12px}
.pill.ov{background:rgba(88,166,255,.16);color:var(--acc)}.pill.un{background:rgba(240,136,62,.16);color:var(--down)}
.trip{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin-top:10px}
.trip div{background:var(--raise);border:1px solid var(--hair);border-radius:11px;padding:10px 12px}
.trip b{display:block;font-size:1.25rem;font-weight:800;font-variant-numeric:tabular-nums}.trip span{color:var(--mute);font-size:.78rem;line-height:1.3;display:block}
.tname{font-size:clamp(1.9rem,8vw,2.8rem);font-weight:800;line-height:1.08;letter-spacing:-.025em;margin:6px 0 4px}
.ctype{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(48px,1fr) auto;gap:12px;align-items:center;padding:11px 0;border-top:1px solid var(--hair);font-size:.93rem;font-weight:600}
.ctype small{color:var(--mute);display:block;font-size:.8rem;font-weight:400}
.ctype .tr{height:8px;background:var(--hair);border-radius:4px;overflow:hidden}.ctype .tr i{display:block;height:100%;border-radius:4px;background:#484f58}
.ctype.me .tr i{background:var(--acc)}.ctype.me .nm{color:var(--fg)}.ctype b{font-variant-numeric:tabular-nums;font-weight:600;color:var(--mute);min-width:44px;text-align:right}
.grp.line>h2 i{background:var(--fg)}.line input[type=range]{--c:var(--fg)}.grp.line .num{border-color:var(--mute)}
.fair{margin-top:12px;padding:12px 14px;border-radius:11px;background:var(--raise);border:1px solid var(--line);font-size:.95rem}.fair b{font-variant-numeric:tabular-nums}
.grp.set>h2 i{background:var(--warn);border-radius:2px}.set input[type=range]{--c:var(--warn)}

/* sideline: Stardew-inspired pixel vignettes for the current league leaders */
.sideline{display:flex;flex-wrap:wrap;gap:12px 18px;margin-top:18px;align-items:flex-start}
.sideline[hidden]{display:none}
.sl-g{min-width:0;flex:none}
.sl-h{font-size:.78rem;font-weight:700;color:var(--mute);margin:0 0 6px 2px}
.sl-row{display:flex;gap:8px;align-items:flex-start}
.sl-p{position:relative;margin:0;width:90px;text-align:center}
.sl-scene{display:block;padding:0;margin:0 auto 5px;background:var(--card);border:1px solid var(--line);border-radius:8px;overflow:hidden;line-height:0;box-shadow:0 2px 6px rgba(0,0,0,.32);transition:transform .12s ease,border-color .12s ease}
.sl-scene:hover{transform:translateY(-1px);border-color:var(--acc)}
.px{display:block;width:88px;height:64px;image-rendering:pixelated}
.sl-p figcaption{display:flex;flex-direction:column;line-height:1.2}
.sl-p b{font-size:.94rem;font-weight:800;font-variant-numeric:tabular-nums}.sl-p span{font-size:.72rem;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.sl-p small{font-size:.68rem;color:var(--mute)}
.sl-note{flex-basis:100%;font-size:.72rem;color:var(--mute);margin:-4px 2px 0}
@keyframes px-bob{0%,49.9%{transform:translateY(0)}50%,100%{transform:translateY(1px)}}
@keyframes px-toss{0%,52%,100%{transform:translateY(0)}58%{transform:translateY(-2px)}66%{transform:translateY(-4px)}76%{transform:translateY(-5px)}86%{transform:translateY(-4px)}93%{transform:translateY(-2px)}}
@keyframes px-tap{0%,78%,88%,100%{transform:translateY(0)}83%,93%{transform:translateY(-1px)}}
@keyframes px-steam{0%,100%{transform:translateY(0);opacity:.85}50%{transform:translateY(-2px);opacity:.35}}
@keyframes px-glow{0%,100%{opacity:1}50%{opacity:.82}}
.px-up{animation:px-bob 1.5s steps(1) infinite}.px-toss{animation:px-toss 2.8s steps(1) infinite}.px-tap{animation:px-tap 3.2s steps(1) infinite}.px-steam{animation:px-steam 2.6s steps(2) infinite}.px-glow{animation:px-glow 3.4s steps(2) infinite}
@media(prefers-reduced-motion:reduce){.px-up,.px-toss,.px-tap,.px-steam,.px-glow{animation:none}}
@media(max-width:979px){.sideline{flex-wrap:nowrap;overflow-x:auto;margin-right:calc(-1*var(--pad));padding-right:var(--pad)}.sl-note{display:none}}

/* ncr */
textarea{width:100%;min-height:120px;background:var(--card);color:var(--fg);border:1px solid var(--line);border-radius:var(--r);padding:14px;font:inherit;resize:vertical}
.ex{display:block;width:100%;text-align:left;background:none;border:0;border-bottom:1px solid var(--hair);padding:12px 4px;min-height:46px;color:var(--fg)}
.ex:hover{background:linear-gradient(90deg,rgba(88,166,255,.07),transparent 70%)}

/* pre-filled model context banner */
.from-watch{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px 14px;margin-top:14px;padding:10px 14px;border-radius:11px;background:rgba(88,166,255,.09);border:1px solid rgba(88,166,255,.28);font-size:.88rem}
.from-watch[hidden]{display:none}
.from-watch b{color:var(--fg)}
.from-watch a{font-weight:600;text-decoration:none}

/* watch page */
.whead{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-end;gap:14px 24px}
.wweek{display:inline-flex;align-items:center;gap:8px;flex:none}
.wweek label{color:var(--mute);font-size:.84rem;font-weight:600}
.wsel{height:42px;border-radius:11px;border:1px solid var(--line);background:var(--card);color:var(--fg);font:inherit;font-weight:600;padding:0 12px}
.watchcols{display:grid;grid-template-columns:minmax(0,1fr);gap:24px}
.wrow{display:grid;grid-template-columns:28px minmax(0,1fr) auto;align-items:start;gap:12px;width:100%;text-align:left;background:none;border:0;border-bottom:1px solid var(--hair);padding:14px 8px;color:inherit;cursor:pointer}
.wrow:hover,.wrow.sel{background:linear-gradient(90deg,rgba(88,166,255,.08),transparent 78%)}
.wrow.sel{box-shadow:inset 3px 0 0 var(--acc)}
.wrank{font-size:.86rem;font-weight:700;color:var(--mute);padding-top:3px;font-variant-numeric:tabular-nums}
.wmatch{display:flex;flex-wrap:wrap;align-items:center;gap:6px 8px;font-weight:800;font-size:1.05rem;letter-spacing:-.01em}
.wmatch .rec{font-weight:500;font-size:.82rem;color:var(--mute);font-variant-numeric:tabular-nums}
.tdot{display:inline-block;width:9px;height:9px;border-radius:3px;flex:none;box-shadow:inset 0 0 0 1px rgba(255,255,255,.18)}
.wmeta{color:var(--mute);font-size:.8rem;margin-top:2px;font-variant-numeric:tabular-nums}
.whook{color:var(--fg);opacity:.86;font-size:.88rem;margin-top:5px;line-height:1.38}
.wscore{text-align:right;min-width:86px;flex:none}
.wscore .sc{font-size:1.35rem;font-weight:800;line-height:1.05;font-variant-numeric:tabular-nums}
.wscore .sc small{font-size:.76rem;color:var(--mute);font-weight:500}
.wscore .pill{margin-top:5px;font-size:.74rem;padding:2px 7px;min-width:0}
.wscore .wlev{display:block;margin-top:4px;font-size:.72rem;color:var(--mute);font-variant-numeric:tabular-nums}
.pill.must{background:rgba(63,185,80,.18);color:var(--up)}
.pill.strong{background:rgba(88,166,255,.18);color:var(--acc)}
.pill.mid{background:rgba(210,153,34,.16);color:var(--warn)}
.wdetail{min-width:0;scroll-margin-top:72px;display:flex;flex-direction:column;gap:16px}
.wbanner{padding:20px 22px}
.wbanner-top{display:flex;justify-content:space-between;align-items:flex-start;gap:16px}
.wteams{display:flex;flex-direction:column;gap:4px;min-width:0}
.wteams h2{font-size:clamp(1.45rem,4vw,1.9rem);font-weight:800;letter-spacing:-.02em;line-height:1.12}
.wsub{color:var(--mute);font-size:.88rem;margin-top:2px}
.wscore-big{text-align:right;flex:none}
.wscore-big .big{font-size:clamp(2.4rem,8vw,3.1rem);margin:0}
.wtags{display:flex;flex-wrap:wrap;gap:6px;margin-top:12px}
.wtag{font-size:.76rem;font-weight:600;color:var(--mute);border:1px solid var(--line);border-radius:7px;padding:2px 8px}
.wversus{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:16px;padding-top:14px;border-top:1px solid var(--hair)}
.wside{background:var(--raise);border:1px solid var(--hair);border-radius:11px;padding:12px 14px}
.wside .sh{display:flex;align-items:center;gap:7px;font-weight:800;font-size:.98rem}
.wside .sh small{margin-left:auto;color:var(--mute);font-weight:600;font-variant-numeric:tabular-nums}
.wside .sm{color:var(--mute);font-size:.8rem;margin-top:4px;line-height:1.4;font-variant-numeric:tabular-nums}
.wside .sranks{display:flex;flex-wrap:wrap;gap:6px;margin-top:7px;font-size:.78rem;font-weight:600;font-variant-numeric:tabular-nums}
.wside .srank{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:2px 7px;color:var(--fg)}
.wside .srank span{color:var(--mute);font-weight:500}
.wfinal{margin-top:14px;padding:12px 14px;border-radius:11px;background:var(--raise);border:1px solid var(--line);font-weight:700;font-size:1rem;font-variant-numeric:tabular-nums}
.wnotes{display:flex;flex-direction:column;gap:12px;margin-bottom:16px}
.wnote{padding-left:12px;border-left:2px solid var(--line)}
.wnote b{display:block;font-size:.82rem;color:var(--acc);margin-bottom:3px}
.wnote p{font-size:.93rem;line-height:1.48;color:var(--fg)}
.wnote p+p{margin-top:6px}
.wdrv{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(60px,1fr) auto;gap:12px;align-items:center;padding:9px 0;border-top:1px solid var(--hair);font-size:.9rem;font-weight:600}
.wdrv small{display:block;color:var(--mute);font-size:.78rem;font-weight:400}
.wdrv .tr{height:8px;background:var(--hair);border-radius:4px;overflow:hidden}
.wdrv .tr i{display:block;height:100%;border-radius:4px;background:var(--acc)}
.wdrv .pts{font-variant-numeric:tabular-nums;color:var(--fg);font-size:.88rem;min-width:56px;text-align:right}
.wdrv .pts span{color:var(--mute);font-weight:400}
.wimp-head{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;margin-bottom:14px}
.wimp-grid{display:grid;grid-template-columns:minmax(0,1fr);gap:12px}
.wimp-box{background:var(--raise);border:1px solid var(--hair);border-radius:11px;padding:13px 14px}
.wimp-box h4{margin:0 0 8px;display:flex;align-items:center;gap:7px;font-size:.95rem;font-weight:800}
.wimp-box h4 .pill{margin-left:auto;font-size:.74rem;padding:2px 7px;min-width:0}
.wmetric{display:grid;grid-template-columns:minmax(0,1fr) auto auto;align-items:center;gap:10px;padding:6px 0;border-top:1px solid var(--hair);font-size:.88rem;font-variant-numeric:tabular-nums}
.wmetric:first-of-type{border-top:0}
.wmetric .ml{color:var(--mute)}
.wmetric .mv{font-weight:700}
.wmetric .mv s{color:var(--mute);text-decoration:none;font-weight:500;margin-right:4px}
.wmetric .pill{font-size:.76rem;padding:2px 7px;min-width:54px}
.wbullets{margin:14px 0 0;padding-left:18px;font-size:.91rem;line-height:1.48}
.wbullets li{margin-bottom:6px}
.wripples{margin-top:14px;padding-top:12px;border-top:1px solid var(--hair)}
.wripples h4{margin:0 0 6px;font-size:.8rem;color:var(--mute);font-weight:700}
.wrip{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:6px 0;font-size:.86rem;border-top:1px solid var(--hair)}
.wrip:first-of-type{border-top:0}
.wpreds{display:flex;flex-direction:column;gap:12px;margin-top:10px}
.wpred{background:var(--raise);border:1px solid var(--hair);border-radius:12px;padding:14px 16px}
.wpred-top{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:6px 10px;margin-bottom:6px}
.wpred-cat{font-size:.75rem;font-weight:700;color:var(--acc);text-transform:uppercase;letter-spacing:.03em}
.wpred-bench{font-size:.78rem;color:var(--mute);font-variant-numeric:tabular-nums}
.wpred h4{margin:0 0 6px;font-size:1rem;font-weight:700;line-height:1.3}
.wpred p{font-size:.89rem;color:var(--fg);opacity:.88;line-height:1.45}
.wpred-act{margin-top:12px;display:flex;align-items:center;gap:10px}
.btn.sm{min-height:36px;padding:0 14px;font-size:.86rem;border-radius:9px}
.wstyles{display:flex;flex-direction:column;gap:12px;margin-top:10px}
.wstyle{background:var(--raise);border:1px solid var(--hair);border-radius:12px;padding:14px 16px}
.wstyle-hd{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px}
.wstyle-hd h4{margin:0;display:flex;align-items:center;gap:7px;font-size:.98rem;font-weight:800}
.wstyle-hd .pill{font-size:.75rem;padding:2px 8px;min-width:0}
.wscheme-bar{display:flex;flex-wrap:wrap;align-items:center;gap:6px 8px;margin-bottom:10px;font-size:.8rem;font-weight:600}
.wscheme{background:var(--card);border:1px solid var(--line);border-radius:7px;padding:3px 9px;color:var(--fg)}
.wscheme-vs{color:var(--mute);font-size:.76rem;font-weight:700;text-transform:uppercase}
.wstyle-clash{font-size:.9rem;line-height:1.48;color:var(--fg);opacity:.92}
.wtrack{margin-top:10px;padding:8px 11px;border-radius:8px;background:var(--card);border:1px solid var(--hair);font-size:.82rem;color:var(--mute);line-height:1.45;font-variant-numeric:tabular-nums}
.wtrack b{color:var(--fg);font-weight:600}
.wwatchfor{margin-top:10px;padding:9px 12px;border-left:3px solid var(--acc);border-radius:0 8px 8px 0;background:rgba(88,166,255,.07);font-size:.87rem;line-height:1.46;color:var(--fg)}
.wwatchfor b{display:block;font-size:.76rem;color:var(--acc);text-transform:uppercase;letter-spacing:.03em;margin-bottom:2px}
.wscale-leg{display:flex;flex-wrap:wrap;align-items:center;gap:6px 12px;margin:8px 0 12px;padding:7px 10px;border-radius:8px;background:var(--raise);border:1px solid var(--hair);font-size:.76rem;color:var(--mute);font-variant-numeric:tabular-nums}
.wscale-leg b{color:var(--fg);font-weight:700}
.wscale-leg .up{color:var(--up);font-weight:700}
.wscale-leg .dn{color:var(--down);font-weight:700}
.wstyle-rt{display:flex;flex-wrap:wrap;align-items:center;gap:7px}
.wstyle-idx{font-size:.77rem;font-weight:700;color:var(--mute);font-variant-numeric:tabular-nums}
.wstyle-idx b{color:var(--fg)}
.wclashes,.wedges{display:grid;grid-template-columns:minmax(0,1fr);gap:8px;margin:10px 0}
.wclash{background:var(--card);border:1px solid var(--hair);border-radius:9px;padding:9px 11px;font-variant-numeric:tabular-nums}
.wclash-hd{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:4px}
.wclash-lbl{font-size:.76rem;font-weight:700;color:var(--mute);letter-spacing:.01em}
.wclash-hd .pill{font-size:.7rem;padding:1px 7px;min-width:0}
.wruler{position:relative;height:24px;margin:2px 0 5px}
.wruler-track{position:absolute;left:0;right:0;top:8px;height:4px;border-radius:2px;background:var(--hair)}
.wruler-mid{position:absolute;left:50%;top:3px;width:1px;height:14px;background:var(--line);transform:translateX(-0.5px)}
.wruler-mid::after{content:"100";position:absolute;top:13px;left:50%;transform:translateX(-50%);font-size:.62rem;font-weight:600;color:var(--mute);opacity:.78;line-height:1}
.wruler-gap{position:absolute;top:8px;height:4px;border-radius:2px;opacity:.75}
.wruler-dot{position:absolute;top:10px;width:10px;height:10px;border-radius:50%;border:2px solid var(--card);transform:translate(-50%,-50%);box-shadow:0 0 0 1px rgba(0,0,0,.35)}
.wclash-vals{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:8px;align-items:start}
.wclash-side{display:flex;flex-direction:column;gap:1px;min-width:0}
.wclash-side.r{text-align:right;align-items:flex-end}
.wclash-num{display:inline-flex;align-items:center;gap:4px;font-size:.86rem;font-weight:800;color:var(--fg);white-space:nowrap}
.wclash-num .dot{width:7px;height:7px}
.wdelta{font-size:.73rem;font-weight:700;color:var(--mute)}
.wdelta.up{color:var(--up)}.wdelta.dn{color:var(--down)}
.wclash-sub{font-size:.71rem;color:var(--mute);line-height:1.25}
.widx{font-weight:800;font-variant-numeric:tabular-nums}.widx.up{color:var(--up)}.widx.dn{color:var(--down)}
.wform-tag{display:inline-flex;align-items:center;gap:4px;font-size:.72rem;font-weight:700;padding:2px 7px;border-radius:6px;border:1px solid var(--hair);font-variant-numeric:tabular-nums}
.wform-tag.hot{color:var(--up);background:rgba(46,204,113,.1);border-color:rgba(46,204,113,.25)}
.wform-tag.cold{color:var(--down);background:rgba(255,107,107,.1);border-color:rgba(255,107,107,.25)}
.wedges-wrap{margin-top:16px;padding-top:14px;border-top:1px solid var(--hair)}
.wedges-wrap h4{margin:0 0 2px;font-size:.92rem;font-weight:800}
.wedges-wrap .note{margin:0 0 10px}

/* watch track record */
.wtabs{margin:18px 0 0}
.tstack{display:flex;flex-direction:column;gap:20px;margin-top:20px}
.tcards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.tcard{padding:16px 18px}
.tcard .tl{color:var(--mute);font-size:.8rem;font-weight:600}
.tcard .tv{font-size:clamp(1.7rem,5vw,2.25rem);font-weight:800;line-height:1.1;margin:4px 0;font-variant-numeric:tabular-nums}
.tcard .ts{color:var(--mute);font-size:.8rem;line-height:1.35;font-variant-numeric:tabular-nums}
.tgrid2{display:grid;grid-template-columns:minmax(0,1fr);gap:20px}
.ttools{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:12px 0 14px}
.ttools .search{max-width:260px;height:40px}
.ttools .wsel{height:40px;font-size:.88rem}
.tgame{border-top:1px solid var(--hair)}
.tgame:last-child{border-bottom:1px solid var(--hair)}
.tgame-hd{display:grid;grid-template-columns:56px minmax(0,1fr) auto;align-items:center;gap:10px 14px;width:100%;text-align:left;background:none;border:0;padding:13px 6px;color:inherit;cursor:pointer}
.tgame-hd:hover{background:linear-gradient(90deg,rgba(88,166,255,.07),transparent 75%)}
.tgame-wk{font-size:.78rem;font-weight:700;color:var(--mute);font-variant-numeric:tabular-nums}
.tgame-main{min-width:0}
.tgame-top{display:flex;flex-wrap:wrap;align-items:center;gap:6px 8px;font-weight:700;font-size:.96rem;font-variant-numeric:tabular-nums}
.tgame-sub{color:var(--mute);font-size:.8rem;margin-top:2px;font-variant-numeric:tabular-nums}
.tgame-rt{display:flex;flex-wrap:wrap;justify-content:flex-end;align-items:center;gap:6px}
.tgame-rt .pill{font-size:.74rem;padding:2px 8px;min-width:0}
.tgame-body{padding:4px 8px 16px;display:flex;flex-direction:column;gap:12px}
.tgame-body[hidden]{display:none}
.tgame-stakes{background:var(--raise);border:1px solid var(--hair);border-radius:10px;padding:10px 13px;font-size:.86rem;line-height:1.45}
.tgame-stakes b{color:var(--acc);font-size:.76rem;text-transform:uppercase;letter-spacing:.03em;margin-right:6px}
.tsides{display:grid;grid-template-columns:minmax(0,1fr);gap:10px}
.tside{background:var(--raise);border:1px solid var(--hair);border-radius:11px;padding:12px 14px;font-size:.85rem}
.tside-h{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:6px;font-weight:800;font-size:.92rem;margin-bottom:8px}
.tside-h .pill{font-size:.73rem;padding:2px 7px;min-width:0}
.tside-row{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:baseline;gap:6px 12px;padding:6px 0;border-top:1px solid var(--hair);line-height:1.4}
.tside-row span{color:var(--mute);font-size:.8rem}
.tside-row .pill{font-size:.72rem;padding:2px 7px;min-width:0}
.tcue-bar{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(60px,1fr) auto;gap:12px;align-items:center;padding:9px 0;border-top:1px solid var(--hair);font-size:.88rem;font-weight:600}
.tcue-bar small{display:block;color:var(--mute);font-size:.76rem;font-weight:400}
.tcue-bar .tr{height:8px;background:var(--hair);border-radius:4px;overflow:hidden}
.tcue-bar .tr i{display:block;height:100%;border-radius:4px;background:var(--acc)}
.mat-tbl th:nth-child(2),.mat-tbl td:nth-child(2){text-align:left;white-space:normal}

/* interactive scheme pills & playbook modal */
button.wscheme{display:inline-flex;align-items:center;gap:6px;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:4px 10px;color:var(--fg);font:inherit;font-size:.8rem;font-weight:600;cursor:pointer;transition:border-color .14s ease,background .14s ease,transform .1s ease}
button.wscheme:hover{border-color:var(--acc);background:rgba(88,166,255,.12);transform:translateY(-1px)}
button.wscheme .sinfo{display:inline-flex;align-items:center;justify-content:center;width:15px;height:15px;border-radius:50%;border:1px solid var(--line);color:var(--acc);font-size:.66rem;font-weight:800;line-height:1}
button.scheme-link{background:none;border:0;padding:0;color:var(--fg);font:inherit;font-weight:600;text-align:left;cursor:pointer;border-bottom:1px dashed var(--line)}
button.scheme-link:hover{color:var(--acc);border-bottom-color:var(--acc)}
.smodal{position:fixed;inset:0;z-index:60;display:flex;align-items:flex-end;justify-content:center;padding:12px;background:rgba(4,9,16,.76);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px)}
.smodal[hidden]{display:none}
.ssheet{width:100%;max-width:620px;max-height:90vh;overflow:auto;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:20px 22px;box-shadow:0 24px 64px rgba(0,0,0,.6)}
.shead{display:flex;justify-content:space-between;align-items:flex-start;gap:14px}
.shead h2{font-size:1.35rem;font-weight:800;letter-spacing:-.02em;line-height:1.15;margin-top:2px}
.shead .stag{color:var(--mute);font-size:.88rem;margin-top:4px;line-height:1.4}
.sclose{width:36px;height:36px;flex:none;border-radius:10px;border:1px solid var(--line);background:var(--raise);color:var(--fg);font-size:1.1rem;font-weight:700;display:inline-flex;align-items:center;justify-content:center}
.sclose:hover{border-color:var(--acc);color:var(--acc)}
.sboard{margin:14px 0 6px;border-radius:12px;overflow:hidden;border:1px solid var(--line);background:#0f1d17}
.sboard svg{display:block;width:100%;height:auto}
.sform-cap{font-size:.8rem;color:var(--mute);display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:6px 12px;margin-bottom:14px}
.sleg{display:inline-flex;flex-wrap:wrap;gap:8px;font-size:.74rem;color:var(--mute)}
.sleg span{display:inline-flex;align-items:center;gap:4px}
.sleg i{display:inline-block;width:10px;height:3px;border-radius:2px}
.ssec{margin-top:12px}
.ssec h4{margin:0 0 4px;font-size:.78rem;font-weight:700;color:var(--acc);text-transform:uppercase;letter-spacing:.03em}
.ssec p{font-size:.91rem;line-height:1.5;color:var(--fg);opacity:.94}
.sexample{margin-top:12px;padding:12px 14px;border-radius:11px;background:var(--raise);border:1px solid var(--hair);border-left:3px solid #f2c14e}
.sexample h4{margin:0 0 4px;font-size:.78rem;font-weight:700;color:#f2c14e;text-transform:uppercase;letter-spacing:.03em}
.sexample p{font-size:.89rem;line-height:1.5;color:var(--fg)}
.sgrid{display:grid;grid-template-columns:minmax(0,1fr);gap:10px;margin-top:12px}
.sbox{background:var(--raise);border:1px solid var(--hair);border-radius:11px;padding:11px 13px}
.sbox b{display:block;font-size:.76rem;text-transform:uppercase;letter-spacing:.03em;margin-bottom:3px}
.sbox.ok b{color:var(--up)}.sbox.cnt b{color:var(--down)}
.sbox p{font-size:.86rem;line-height:1.45;color:var(--fg);opacity:.9}
.splay-btn{display:inline-flex;align-items:center;gap:5px;padding:4px 10px;border-radius:7px;border:1px solid var(--line);background:var(--raise);color:var(--fg);font:inherit;font-size:.75rem;font-weight:700;cursor:pointer;transition:border-color .14s ease,background .14s ease}
.splay-btn:hover{border-color:var(--acc);background:rgba(88,166,255,.14);color:var(--acc)}
.mboard{margin:10px 0;border-radius:11px;overflow:hidden;border:1px solid var(--hair);background:#0f1d17}
.mboard-bar{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:6px 10px;padding:7px 11px;background:rgba(13,17,23,.82);border-bottom:1px solid var(--hair);font-size:.75rem;color:var(--mute)}
.mboard-bar b{color:var(--fg);font-weight:700}
.mboard-bar .mleg{display:inline-flex;flex-wrap:wrap;align-items:center;gap:8px}
.mboard-bar .mleg span{display:inline-flex;align-items:center;gap:4px}
.mboard svg{display:block;width:100%;height:auto}
@keyframes snapDraw{to{stroke-dashoffset:0}}
@keyframes snapPulse{0%{r:4;opacity:.95}100%{r:14;opacity:0}}
.s-pulse{fill:none;stroke:#f2c14e;stroke-width:2;opacity:0}
.s-pulse.go{animation:snapPulse .9s ease-out 1}
.sperf{margin-top:12px;padding:12px 14px;border-radius:11px;background:var(--raise);border:1px solid var(--hair)}
.sperf h4{margin:0 0 8px;font-size:.78rem;font-weight:700;color:var(--acc);text-transform:uppercase;letter-spacing:.03em}
.sperf-kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;font-variant-numeric:tabular-nums}
.sperf-k{background:var(--card);border:1px solid var(--hair);border-radius:8px;padding:7px 9px}
.sperf-k span{display:block;font-size:.7rem;color:var(--mute)}
.sperf-k b{font-size:1rem;font-weight:800;color:var(--fg)}
.sperf-match{margin-top:8px;display:flex;flex-wrap:wrap;gap:6px 14px;font-size:.8rem;color:var(--mute)}
.sperf-match b{color:var(--fg)}

/* track record advanced verification views */
.tchart-head{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-start;gap:10px;margin-bottom:10px}
.tseries{display:flex;flex-wrap:wrap;gap:6px}
.tseries-btn{display:inline-flex;align-items:center;gap:6px;padding:4px 10px;border-radius:999px;border:1px solid var(--hair);background:var(--raise);color:var(--mute);font:inherit;font-size:.76rem;font-weight:700;cursor:pointer;transition:border-color .14s,color .14s}
.tseries-btn i{width:8px;height:8px;border-radius:50%;display:inline-block}
.tseries-btn[aria-pressed="true"]{color:var(--fg);border-color:var(--line);background:rgba(255,255,255,.05)}
.tchart-box{border:1px solid var(--hair);border-radius:11px;background:var(--raise);padding:10px 10px 6px}
.tchart-box svg{display:block;width:100%;height:auto}
.tchart-tip{margin-top:8px;padding:7px 11px;border-radius:8px;background:var(--card);border:1px solid var(--hair);font-size:.8rem;color:var(--mute);font-variant-numeric:tabular-nums;display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center}
.tchart-tip b{color:var(--fg)}
.tmver-grid{display:grid;grid-template-columns:minmax(0,1fr);gap:14px;margin-top:12px}
.tmver-col{background:var(--raise);border:1px solid var(--hair);border-radius:11px;padding:13px 15px}
.tmver-col h4{margin:0 0 2px;font-size:.88rem;font-weight:800}
.tmver-col .note{margin:0 0 10px;font-size:.78rem}
.tmver-row{padding:8px 0;border-top:1px solid var(--hair);font-variant-numeric:tabular-nums}
.tmver-row:first-of-type{border-top:0;padding-top:2px}
.tmver-top{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-size:.84rem;font-weight:700;margin-bottom:5px}
.tmver-top small{color:var(--mute);font-size:.74rem;font-weight:500}
.tmver-bars{display:flex;flex-direction:column;gap:4px}
.tmver-line{display:grid;grid-template-columns:82px minmax(0,1fr) 44px;align-items:center;gap:8px;font-size:.75rem;color:var(--mute)}
.tmver-tr{position:relative;height:7px;border-radius:4px;background:var(--card);overflow:hidden}
.tmver-tr i{display:block;height:100%;border-radius:4px}
.tmver-tr::after{content:"";position:absolute;left:50%;top:0;bottom:0;width:1px;background:var(--fg);opacity:.3}
.tmver-pct{text-align:right;font-weight:700;color:var(--fg)}
.hmap-head{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;margin-bottom:10px}
.hmap-wrap{overflow-x:auto;margin-top:8px;border:1px solid var(--hair);border-radius:10px;background:var(--raise)}
.hmap{width:100%;border-collapse:collapse;font-size:.76rem;font-variant-numeric:tabular-nums}
.hmap th,.hmap td{border:1px solid var(--hair);padding:6px 6px;text-align:center}
.hmap th{background:var(--card);color:var(--mute);font-weight:700;font-size:.71rem;line-height:1.2;vertical-align:bottom}
.hmap th:first-child,.hmap td:first-child{text-align:left;position:sticky;left:0;z-index:2;background:var(--card);min-width:142px;max-width:170px;padding:6px 9px}
.hmap th button.scheme-link{font-size:.71rem;line-height:1.2}
.hmap td:first-child button.scheme-link{font-size:.75rem}
.hmap-btn{width:100%;min-width:56px;min-height:38px;border:0;border-radius:6px;padding:4px 3px;color:var(--fg);font:inherit;cursor:pointer;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;transition:transform .1s ease,box-shadow .14s ease}
.hmap-btn:hover{transform:scale(1.04);box-shadow:0 0 0 1.5px var(--acc)}
.hmap-btn b{font-size:.78rem;font-weight:800;line-height:1.1}
.hmap-btn span{font-size:.66rem;color:rgba(230,237,243,.72);line-height:1}
.hmap-empty{color:var(--mute);opacity:.35;font-size:.74rem}
.tfilter-chip{display:inline-flex;align-items:center;gap:6px;padding:4px 10px;border-radius:999px;background:rgba(88,166,255,.14);border:1px solid rgba(88,166,255,.35);color:var(--acc);font-size:.78rem;font-weight:700;cursor:pointer}
@media(min-width:640px){.smodal{align-items:center;padding:24px}.sgrid{grid-template-columns:1fr 1fr}}

@media(min-width:700px){
  .fig{grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:24px;align-items:center}
  .row{padding:14px 10px}
  .wimp-grid,.tsides,.wclashes,.wedges,.tmver-grid{grid-template-columns:1fr 1fr}
}
@media(max-width:519px){.row .spark{display:none}.row{grid-template-columns:minmax(0,1fr) auto}.wversus,.tcards{grid-template-columns:1fr}.tgame-hd{grid-template-columns:44px minmax(0,1fr)}.tgame-rt{grid-column:2;justify-content:flex-start}}
@media(min-width:980px){
  :root{--pad:32px}
  .hubcols{grid-template-columns:minmax(0,1fr) 400px;gap:36px;align-items:start}
  .watchcols{grid-template-columns:minmax(340px,.92fr) minmax(0,1.18fr);gap:28px;align-items:start}
  .wslate{position:sticky;top:76px;max-height:calc(100vh - 96px);overflow:auto;padding-right:4px}
  .tcards{grid-template-columns:repeat(4,minmax(0,1fr))}
  .tgrid2{grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);align-items:start}
  .panel{display:block;position:sticky;top:76px;padding:22px}
  .panel h2{font-size:1.35rem;font-weight:800;letter-spacing:-.015em}
  .panel .sub{color:var(--mute);font-size:.93rem;margin:6px 0 16px}
  .panel .ph{color:var(--mute);font-size:.82rem;font-weight:700;margin:20px 0 4px}
  .panel .big{font-size:3rem}
  .panel .btn{width:100%;margin-top:20px}
  .mhead{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px 40px;align-items:end}.mhead .sideline{margin-top:0;justify-content:flex-end;max-width:640px}.mhead .sl-note{text-align:right}
  .cols{grid-template-columns:380px minmax(0,1fr);gap:28px;align-items:start}
  .inputs{position:sticky;top:76px;max-height:calc(100vh - 96px);overflow:auto;padding:6px 20px 0}
  .actions{position:sticky;bottom:0;left:auto;right:auto;margin:0 -20px;padding:14px 20px;background:var(--card);-webkit-backdrop-filter:none;backdrop-filter:none;border-top:1px solid var(--hair);border-radius:0 0 var(--r) var(--r)}
  .actions .mini{display:none}#dyno{flex:1}
  body.has-actions .wrap{padding-bottom:72px}
  .hero{padding:26px 28px}
}
@media(min-width:1180px){.below{grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);align-items:start}}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;transition:none!important}}
"""

HEAD = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="theme-color" content="#07080A">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%2307080A'/%3E%3Crect x='6' y='17' width='5' height='9' fill='%23646D7E'/%3E%3Crect x='13' y='11' width='5' height='15' fill='%23F2F4F8'/%3E%3Crect x='20' y='6' width='6' height='20' fill='%232EE6A6'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700;800&family=Instrument+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&display=swap" rel="stylesheet">
<title>__TITLE__</title><style>""" + CSS + """</style></head><body>"""

HUB = HEAD.replace("__TITLE__", "ddyno") + """
<header class="top"><a class="brand" href="/"><i></i>ddyno</a><nav class="nav" aria-label="Primary"><a href="/" class="on">Models</a><a href="/watch">Why Watch</a><a href="/matchups">Matchups</a><a href="/efficiency">Efficiency</a></nav></header>
<div class="wrap">
<h1 class="title">Models<span id="count">Loading</span></h1>
<p class="lede">Set the inputs, press Dyno, and see what each model predicts and why.</p>
<div class="sideline" id="sideline" hidden></div>
<div class="tools"><input class="search" id="q" type="search" placeholder="Search models" aria-label="Search models"><div class="seg" id="cats" role="group" aria-label="Category"></div></div>
<div class="hubcols"><div id="list"></div><aside class="panel card" id="panel" aria-live="polite"></aside></div>
<footer>Model numbers are test results on games each model never saw.</footer>
</div>
<script>__FIGJS__</script>
<script>
const $=id=>document.getElementById(id);
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
Sideline.mount($('sideline'),'hub');
const NS='http://www.w3.org/2000/svg';
const svg=(n,at)=>{const e=document.createElementNS(NS,n);Object.keys(at).forEach(k=>e.setAttribute(k,at[k]));return e};
const n1=v=>(Math.round(v*10)/10).toFixed(1), sg=v=>(v>0?'+':v<0?'−':'')+n1(Math.abs(v));
let models=[],metas={},preds={},cat='All',sel=null;
const wide=()=>matchMedia('(min-width:980px)').matches;

/* headline test metric for a model, straight from its card */
function stat(meta){
  if(meta.type==='kmeans'){const cs=meta.card.clusters;
    return {value:String(cs.length),unit:'game types',pill:'Unsupervised',rows:cs.map(c=>({name:c.name,v:c.share,show:Math.round(c.share*100)+'%'})),flat:true,
      caption:'Share of past games in each type'}}
  const a=meta.card.accuracy.filter(x=>x.accuracy!=null||x.mae!=null),me=a[0],rest=a.slice(1);
  if(meta.type!=='linear_regression'){const best=Math.max(...rest.map(x=>x.accuracy));
    return {value:Math.round(me.accuracy*100)+'%',unit:'accuracy',diff:(me.accuracy-best)*100,good:me.accuracy>best,suffix:' pts',
      rows:a.map(x=>({name:x.name,v:x.accuracy,show:Math.round(x.accuracy*100)+'%'})),caption:'Share of test games picked right'}}
  const best=Math.min(...rest.map(x=>x.mae));
  return {value:n1(me.mae),unit:'pts avg miss',diff:me.mae-best,good:me.mae<best,suffix:' pts',
    rows:a.map(x=>({name:x.name,v:x.mae,show:n1(x.mae)+' pts'})),caption:'Average miss on test games (lower is better)'};
}
function spark(st){
  const h=8*st.rows.length-3,s=svg('svg',{viewBox:'0 0 64 '+h,width:64,height:h,'class':'spark','aria-hidden':'true'}),mx=Math.max(...st.rows.map(r=>r.v));
  st.rows.forEach((r,i)=>s.appendChild(svg('rect',{x:0,y:i*8,width:Math.max(3,r.v/mx*64),height:5,rx:2.5,fill:(i&&!st.flat)?'#484f58':'#58a6ff'})));
  return s;
}
function row(m){
  const a=el('a','row'+(sel===m.slug?' sel':''));a.href=m.url;a.dataset.slug=m.slug;
  const l=el('div');l.appendChild(el('h3',null,m.name));l.appendChild(el('p',null,m.summary));a.appendChild(l);
  const meta=metas[m.slug],rt=el('div','rt');
  if(meta){const st=stat(meta);a.appendChild(spark(st));
    const v=el('span','val',st.value);v.appendChild(el('small',null,st.unit));rt.appendChild(v);
    const p=st.pill?el('span','pill flat',st.pill):el('span','pill '+(Math.abs(st.diff)<0.05?'flat':st.good?'up':'dn'),sg(st.diff)+st.suffix);if(!st.pill)p.title='Compared with the best other method';rt.appendChild(p);
  }else{a.appendChild(el('span','spark'));rt.appendChild(el('span','pill '+(m.pill&&m.pill!=='Demo'?'strong':'flat'),m.pill||'App'))}
  a.appendChild(rt);
  a.addEventListener('mouseenter',()=>{if(wide())pick(m.slug)});a.addEventListener('focus',()=>{if(wide())pick(m.slug)});
  return a;
}
function draw(){
  const q=$('q').value.trim().toLowerCase(),list=$('list'),cats=[...new Set(models.map(m=>m.category))];
  $('cats').replaceChildren(...['All',...cats].map(c=>{const b=el('button',null,c);b.type='button';b.setAttribute('aria-pressed',c===cat);b.onclick=()=>{cat=c;draw()};return b}));
  const show=models.filter(m=>(cat==='All'||m.category===cat)&&(!q||(m.name+' '+m.summary+' '+m.category).toLowerCase().includes(q)));
  list.replaceChildren();
  if(!show.length){const e=el('p','empty','No models match that search.');const b=el('button','btn ghost','Clear search');b.onclick=()=>{$('q').value='';cat='All';draw()};
    list.appendChild(e);list.appendChild(b);return}
  cats.forEach(c=>{const ms=show.filter(m=>m.category===c);if(!ms.length)return;
    const g=el('section','group'),h=el('div','sech');h.appendChild(el('span',null,c));h.appendChild(el('span',null,ms.length+(ms.length===1?' item':' items')));
    const r=el('div','rows');ms.forEach(m=>r.appendChild(row(m)));g.appendChild(h);g.appendChild(r);list.appendChild(g)});
}
function pick(slug){
  if(sel===slug)return;sel=slug;
  document.querySelectorAll('.row').forEach(r=>r.classList.toggle('sel',r.dataset.slug===slug));
  panel();
}
function panel(){
  const p=$('panel'),m=models.find(x=>x.slug===sel);if(!m){p.replaceChildren();return}
  const meta=metas[m.slug];p.replaceChildren();
  p.appendChild(el('p','eyebrow',m.category));p.appendChild(el('h2',null,m.name));p.appendChild(el('p','sub',m.summary));
  if(meta){
    p.appendChild(el('p','ph','With typical inputs'));const box=el('div');p.appendChild(box);preview(m.slug,meta,box);
    const st=stat(meta);p.appendChild(el('p','ph',st.caption));const mx=Math.max(...st.rows.map(r=>r.v));
    st.rows.forEach((r,i)=>{const d=el('div','rank'+((i&&!st.flat)?'':' me'));d.appendChild(el('span',null,r.name));const t=el('div','tr'),b=el('i');b.style.width=(r.v/mx*100)+'%';t.appendChild(b);d.appendChild(t);d.appendChild(el('b',null,r.show));p.appendChild(d)});
    p.appendChild(el('p','ph','Details'));
    const kv=(k,v)=>{const d=el('div','kv');d.appendChild(el('span',null,k));d.appendChild(el('b',null,v));p.appendChild(d)};
    kv('Inputs you set',meta.features.length);kv('Trained on',meta.card.n_games.toLocaleString()+' games');kv('Seasons',meta.card.seasons[0]+' to '+meta.card.seasons[1]);kv('Last trained',meta.card.trained_on);
  }
  const b=el('a','btn',meta?'Open model':(m.cta||'Open app'));b.href=m.url;p.appendChild(b);
}
function preview(slug,meta,box){
  const paint=r=>{if(!box.isConnected)return;box.replaceChildren();
    if(r.kind==='cluster'){box.appendChild(el('div','tname',r.cluster.name));
      box.appendChild(el('p','note','Games of this type average '+n1(r.cluster.profile.final_total)+' final points; the home team wins '+Math.round(r.cluster.profile.home_win*100)+'%.'));return}
    if(r.kind==='probability'){const pc=Math.round(r.probability*100),duo=el('div','duo'),l=el('div'),rt=el('div','r');
      const a=el('span');a.appendChild(el('i'));a.appendChild(document.createTextNode(r.labels.positive));l.appendChild(a);l.appendChild(el('div','big',pc+'%'));
      const c=el('span');c.appendChild(document.createTextNode(r.labels.negative));c.appendChild(el('i'));rt.appendChild(c);rt.appendChild(el('div','big',(100-pc)+'%'));
      duo.appendChild(l);duo.appendChild(rt);box.appendChild(duo);const s=el('div','split'),i=el('i');i.style.width=(r.probability*100)+'%';s.appendChild(i);box.appendChild(s);
    }else{const u=meta.target.unit||'',big=el('div','big',n1(r.prediction));big.appendChild(el('small',null,u));box.appendChild(big);
      box.appendChild(el('p','note','Likely range '+Math.round(r.intervals['80'].low)+' to '+Math.round(r.intervals['80'].high)+' '+u))}};
  if(preds[slug])return paint(preds[slug]);
  box.appendChild(el('p','note','Running the model'));
  const inputs={};meta.features.forEach(f=>inputs[f.name]=f.default);
  fetch('/api/models/'+slug+'/predict',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({inputs})})
    .then(r=>r.ok?r.json():Promise.reject()).then(r=>{preds[slug]=r;if(sel===slug)paint(r)}).catch(()=>{if(box.isConnected)box.replaceChildren(el('p','note','Preview unavailable right now.'))});
}
$('q').addEventListener('input',draw);
fetch('/api/models').then(r=>r.json()).then(d=>{
  models=d.models;const cats=new Set(models.map(m=>m.category)).size;
  $('count').textContent=models.length+' live in '+cats+(cats===1?' category':' categories');
  draw();
  return Promise.all(models.filter(m=>m.url.indexOf('/m/')===0).map(m=>fetch('/api/models/'+m.slug).then(r=>r.ok?r.json():null).then(j=>{if(j)metas[m.slug]=j}).catch(()=>{})));
}).then(()=>{draw();if(models.length){sel=null;pick(models[0].slug)}})
.catch(()=>{$('count').textContent='Unavailable';$('list').replaceChildren(el('p','empty','Could not load the models. Refresh to try again.'))});
</script></body></html>"""

MODEL = HEAD.replace("__TITLE__", "__NAME__ · ddyno") + """
<header class="top"><a class="brand" href="/"><i></i>ddyno</a><span class="crumb" id="crumb"></span><nav class="nav" aria-label="Primary"><a href="/" class="on">Models</a><a href="/watch">Why Watch</a><a href="/matchups">Matchups</a><a href="/efficiency">Efficiency</a></nav></header>
<div class="wrap">
<div class="mhead"><div><p class="eyebrow" id="cat"></p><h1 class="title" id="name">__NAME__</h1><p class="lede" id="summary"></p><div class="from-watch" id="fromWatch" hidden></div></div>
<div class="sideline" id="sideline" hidden></div></div>
<div class="cols">
  <section class="inputs card" id="inputs" aria-label="Inputs">
    <div id="groups"></div>
    <div class="actions"><button class="mini" id="mini" type="button" aria-label="Jump to the prediction"><span id="miniLab">Prediction</span><b id="miniVal">–</b></button>
      <button class="btn ghost" id="reset" type="button">Reset</button><button class="btn" id="dyno" type="button">Dyno</button></div>
  </section>
  <div id="out">
    <div class="seg tabs" role="tablist" aria-label="Model sections">
      <button role="tab" id="t-pred" aria-selected="true" aria-controls="p-pred" type="button">Prediction</button>
      <button role="tab" id="t-diag" aria-selected="false" aria-controls="p-diag" type="button">Diagnostics</button>
      <button role="tab" id="t-about" aria-selected="false" aria-controls="p-about" type="button">About</button>
    </div>
    <div class="pane" id="p-pred" role="tabpanel" aria-labelledby="t-pred"><p class="stalemsg">Inputs changed. Press Dyno to update the prediction.</p><div id="result"><p class="empty">Running the model with typical inputs.</p></div></div>
    <div class="pane" id="p-diag" role="tabpanel" aria-labelledby="t-diag" hidden><p class="note" id="diagLede" style="margin-bottom:10px"></p><div id="plotList"></div></div>
    <div class="pane about card blk" id="p-about" role="tabpanel" aria-labelledby="t-about" hidden></div>
    <footer id="foot"></footer>
  </div>
</div>
</div>
<script>__FIGJS__</script>
<script>
const SLUG="__SLUG__";
const $=id=>document.getElementById(id);
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
const n1=v=>(Math.round(v*10)/10).toString(), n0=v=>Math.round(v).toString();
const sg=v=>(v>0?'+':v<0?'−':'')+Math.abs(v).toFixed(1);
let meta,vals={},pvals={},ctl={},lineInput,ran=false,last=null,cut=null;
document.body.classList.add('has-actions');
Sideline.mount($('sideline'),SLUG);

function tab(id){['pred','diag','about'].forEach(k=>{$('t-'+k).setAttribute('aria-selected',k===id);$('p-'+k).hidden=k!==id})}
['pred','diag','about'].forEach(k=>$('t-'+k).onclick=()=>tab(k));
function stale(){if(ran)$('p-pred').classList.add('stale')}

function field(f,store){store=store||vals;
  if(f.choices){const w=el('div','f'),seg=el('div','choice'),btn={};w.appendChild(el('label',null,f.label));
    const set=(v,user)=>{store[f.name]=v;Object.keys(btn).forEach(k=>{btn[k].className=(+k===v?'on':'');btn[k].setAttribute('aria-pressed',+k===v)});if(user)stale()};
    Object.keys(f.choices).forEach(k=>{const b=el('button',null,f.choices[k]);b.type='button';b.onclick=()=>set(+k,true);btn[k]=b;seg.appendChild(b)});
    ctl[f.name]=set;set(f.default);w.appendChild(seg);w.appendChild(el('p',null,f.description));return w}
  const w=el('div','f'),h=el('div','fh'),lab=el('label',null,f.label);
  if(f.unit)lab.appendChild(el('small',null,f.unit));
  const num=el('input','num');num.type='number';num.inputMode='decimal';num.step=f.step;num.min=f.hard_min;num.max=f.hard_max;
  const rng=el('input');rng.type='range';rng.min=f.min;rng.max=f.max;rng.step=f.step;
  lab.htmlFor=num.id='n_'+f.name;rng.setAttribute('aria-label',f.label);
  const set=(v,from)=>{v=Math.min(f.hard_max,Math.max(f.hard_min,v));store[f.name]=v;if(from!=='num')num.value=v;if(from!=='rng')rng.value=v;
    rng.style.setProperty('--p',Math.min(100,Math.max(0,(v-f.min)/(f.max-f.min)*100))+'%');if(from)stale()};
  rng.oninput=()=>set(parseFloat(rng.value),'rng');
  num.oninput=()=>{const v=parseFloat(num.value);if(!isNaN(v))set(v,'num')};
  num.onblur=()=>{num.value=store[f.name]};
  ctl[f.name]=set;set(f.default);
  h.appendChild(lab);h.appendChild(num);w.appendChild(h);w.appendChild(rng);w.appendChild(el('p',null,f.description));
  return w;
}
function build(){
  $('cat').textContent=meta.category;$('crumb').textContent=meta.category;$('name').textContent=meta.name;$('summary').textContent=meta.summary;
  const box=$('groups'),sides=[['home','Home'],['away','Away']].filter(s=>meta.features.some(f=>f.side===s[0]));
  const grp=(cls,title,fs)=>{const g=el('div','grp '+cls),h=el('h2');h.appendChild(el('i'));h.appendChild(document.createTextNode(title));g.appendChild(h);fs.forEach(f=>g.appendChild(field(f)));box.appendChild(g);return g};
  const ln=meta.features.filter(f=>f.side==='line');if(ln.length)grp('line','Your total',ln);
  sides.forEach(([k,title])=>grp(k,title,meta.features.filter(f=>f.side===k)));
  const sh=meta.features.filter(f=>f.side==='shared');
  if(sh.length)grp('shared',sides.length?'Game context':'Inputs',sh);
  if(meta.compare_line){const g=grp('shared','Compare',[]),w=el('div','f'),h=el('div','fh'),lab=el('label',null,meta.compare_line.label);
    lineInput=el('input','num');lineInput.type='number';lineInput.inputMode='decimal';lineInput.step=meta.compare_line.step;lineInput.placeholder='–';lineInput.id='line';lab.htmlFor='line';
    lineInput.oninput=stale;h.appendChild(lab);h.appendChild(lineInput);w.appendChild(h);g.appendChild(w)}
  if((meta.controls||[]).length){const g=grp('shared set','Model settings',[]);
    meta.controls.forEach(c=>g.appendChild(field({name:c.name,label:c.label,unit:'',step:c.step,min:c.min,max:c.max,hard_min:c.min,hard_max:c.max,default:c.default,description:c.description},pvals)))}
  if(meta.target.cutoff)cut=meta.target.cutoff.default;
  $('miniLab').textContent=meta.target.label;
  plots();about();$('foot').textContent=meta.card.disclaimer||'';
}
function plots(){
  const box=$('plotList'),ps=meta.plots||[];
  if(!ps.length){$('diagLede').textContent='';box.appendChild(el('p','empty','No diagnostic plots have been published for this model yet.'));return}
  $('diagLede').textContent='The standard checks for this kind of model, drawn from its real test games, each with a short reading guide.';
  ps.forEach(p=>{const f=el('figure','fig');f.style.margin='0';const im=el('img');im.src=p.url;im.loading='lazy';im.alt=p.title+'. '+p.text;f.appendChild(im);
    const c=el('figcaption');c.appendChild(el('h3',null,p.title));c.appendChild(el('p',null,p.text));c.appendChild(el('span','tool','Made with '+p.tool));f.appendChild(c);box.appendChild(f)});
}
function about(){
  const c=meta.card,b=$('p-about');
  b.appendChild(el('h3',null,'What the model learned'));
  const ul=el('ul');c.findings.forEach(t=>ul.appendChild(el('li',null,t)));b.appendChild(ul);
  const table=(head,rows,first)=>{const t=el('table'),hr=el('tr');head.forEach(x=>hr.appendChild(el('th',null,x)));t.appendChild(hr);
    rows.forEach((cells,i)=>{const r=el('tr',first&&!i?'me':'');cells.forEach(x=>r.appendChild(el('td',null,x)));t.appendChild(r)});const w=el('div','tw');w.appendChild(t);return w};
  const sections=()=>(c.sections||[]).forEach(sec=>{b.appendChild(el('h3',null,sec.title));(sec.paragraphs||[]).forEach(t=>{const p=el('p',null,t);p.style.marginBottom='8px';b.appendChild(p)});
    if(sec.table)b.appendChild(table(sec.table.head,sec.table.rows,!!sec.note));if(sec.note)b.appendChild(el('p','note',sec.note))});
  if(!c.accuracy)sections();
  if(c.accuracy){
  b.appendChild(el('h3',null,'How accurate is it?'));
  b.appendChild(el('p','note','Tested on the '+c.holdout_label+'.'));
  const cols=c.accuracy_columns||[['mae','Average miss','pts'],['rmse','RMSE','num1'],['r2','R²','num']];
  const show=(v,k)=>v==null?'–':k==='pct'?Math.round(v*100)+'%':k==='pts'?v.toFixed(1)+' pts':k==='pct1'?(v*100).toFixed(1)+'%':k==='num1'?v.toFixed(1):k==='num3'?v.toFixed(3):v.toFixed(2);
  const t=el('table'),hr=el('tr');['Method',...cols.map(x=>x[1])].forEach(x=>hr.appendChild(el('th',null,x)));t.appendChild(hr);
  c.accuracy.forEach((a,i)=>{const r=el('tr',i?'':'me');r.appendChild(el('td',null,a.name));cols.forEach(x=>r.appendChild(el('td',null,show(a[x[0]],x[2]))));t.appendChild(r)});
  const tw=el('div','tw');tw.appendChild(t);b.appendChild(tw);
  b.appendChild(el('p','note',c.metric_note||'Average miss is how far off the prediction was on a typical game. RMSE is similar but punishes big misses more. R² is the share of game-to-game differences the method explains (1.00 would be perfect).'));
  sections();}
  if(c.roc&&!(meta.plots||[]).length){b.appendChild(el('h3',null,'ROC curve'));
    const NS='http://www.w3.org/2000/svg',sv=document.createElementNS(NS,'svg');sv.setAttribute('viewBox','0 0 220 220');sv.setAttribute('class','roc');
    const mk=(n,at)=>{const e=document.createElementNS(NS,n);Object.keys(at).forEach(k=>e.setAttribute(k,at[k]));sv.appendChild(e);return e};
    mk('rect',{x:30,y:10,width:180,height:180,fill:'none',stroke:'#30363d'});
    mk('line',{x1:30,y1:190,x2:210,y2:10,stroke:'#8b949e','stroke-dasharray':'4 4'});
    mk('polyline',{points:c.roc.map(p=>(30+p[0]*180)+','+(190-p[1]*180)).join(' '),fill:'none',stroke:'#58a6ff','stroke-width':3});
    mk('text',{x:120,y:212,fill:'#8b949e','font-size':11,'text-anchor':'middle'}).textContent='False alarms (away wins called home)';
    mk('text',{x:12,y:100,fill:'#8b949e','font-size':11,'text-anchor':'middle',transform:'rotate(-90 12 100)'}).textContent='Home wins caught';
    b.appendChild(sv);
    b.appendChild(el('p','note','The further the blue line bows toward the top-left corner, the better the model separates wins from losses. The dashed line is a coin flip.'))}
  if(c.calibration){b.appendChild(el('h3',null,'Can you trust the percentages?'));
    b.appendChild(el('p','note','Test games grouped by what the model said, next to what really happened. Close numbers mean the percentages are honest.'));
    const ct=el('table'),ch=el('tr');['Model said','Games','Avg predicted',c.calibration_label||'Home actually won'].forEach(x=>ch.appendChild(el('th',null,x)));ct.appendChild(ch);
    c.calibration.forEach(k=>{const r=el('tr');[k.range,k.n,Math.round(k.predicted*100)+'%',Math.round(k.actual*100)+'%'].forEach(x=>r.appendChild(el('td',null,x)));ct.appendChild(r)});
    const cw=el('div','tw');cw.appendChild(ct);b.appendChild(cw);
    if(c.confident&&c.confident.accuracy!=null&&c.confident.tossup_accuracy!=null)b.appendChild(el('p',null,'When the model was at least 80% sure (about '+Math.round(c.confident.share*100)+'% of test games), it was right '+Math.round(c.confident.accuracy*100)+'% of the time. When it was under 60% sure, it was right '+Math.round(c.confident.tossup_accuracy*100)+'% of the time.'))}
  if(c.coverage){b.appendChild(el('h3',null,'Can you trust the range?'));
    b.appendChild(el('p',null,'In the test games, the real final score landed inside the 80% range '+Math.round(c.coverage['80']*100)+'% of the time and inside the 95% range '+Math.round(c.coverage['95']*100)+'% of the time. That is what honest ranges should do.'))}
  b.appendChild(el('h3',null,'Limitations'));
  const ul2=el('ul');c.limitations.forEach(t=>ul2.appendChild(el('li',null,t)));b.appendChild(ul2);
  const tn=el('p','note',(c.model_kind||'Linear regression')+' trained on '+c.n_games.toLocaleString()+' games from the '+c.seasons[0]+' to '+c.seasons[1]+' seasons, after testing '+c.candidates_tested+' candidate inputs'+(c.sections?' and the settings shown above':'')+'. Last trained '+c.trained_on+'. Data: nflverse.');
  tn.style.marginTop='18px';b.appendChild(tn);
}
function below(box,r,note,head,pf){pf=pf||sg;
  const g=el('div','below');
  const why=el('div','card blk');why.appendChild(el('h3',null,'The short version'));why.appendChild(el('p',null,r.synopsis));
  if(r.warnings.length){const w=el('div','warnbox');w.appendChild(el('b',null,'Unusual inputs'));const ul=el('ul');r.warnings.forEach(t=>ul.appendChild(el('li',null,t)));w.appendChild(ul);why.appendChild(w)}
  g.appendChild(why);
  const d=el('div','card blk');d.appendChild(el('h3',null,head||'What moved this prediction'));const nt=el('p','note',note);nt.style.marginBottom='10px';d.appendChild(nt);
  const mx=Math.max(1,...r.drivers.map(x=>Math.abs(x.effect)));
  r.drivers.forEach(x=>{const row=el('div','drv'),nm=el('div','nm',(x.side?x.side+' ':'')+x.label.toLowerCase().replace(/^./,c=>x.side?c:c.toUpperCase()));
    nm.appendChild(el('small',null,(x.value_label||n1(x.value)+(x.unit?' '+x.unit:''))+(x.computed?' (computed)':'')+(x.typical!=null?', typical '+n1(x.typical):'')));
    const tr=el('div','tr'),i=el('i'),w=Math.abs(x.effect)/mx*50;i.style.width=w+'%';i.style.left=x.effect>=0?'50%':(50-w)+'%';
    i.style.background=x.effect>=0?'var(--up)':'var(--neg)';tr.appendChild(i);
    const tiny=Math.abs(x.effect)<0.05;row.appendChild(nm);row.appendChild(tr);row.appendChild(el('span','pill '+(tiny?'flat':x.effect>=0?'up':'dn'),tiny?'0.0':pf(x.effect)));d.appendChild(row)});
  g.appendChild(d);box.appendChild(g);
}
function renderProb(r){
  const box=$('result');box.replaceChildren();const p=r.probability,P=r.labels.positive,N=r.labels.negative,pc=Math.round(p*100),T=meta.target;
  const hero=el('div','card hero');hero.appendChild(el('p','lab',r.headline||T.headline||'Chance to win the game'));
  const duo=el('div','duo'),l=el('div'),rt=el('div','r');
  const a=el('span');a.appendChild(el('i'));a.appendChild(document.createTextNode(P));l.appendChild(a);l.appendChild(el('div','big',pc+'%'));
  const c=el('span');c.appendChild(document.createTextNode(N));c.appendChild(el('i'));rt.appendChild(c);rt.appendChild(el('div','big',(100-pc)+'%'));
  duo.appendChild(l);duo.appendChild(rt);hero.appendChild(duo);
  const sp=el('div','split'),i=el('i');i.style.width=(p*100)+'%';sp.appendChild(i);hero.appendChild(sp);
  if(r.intervals){const i95=r.intervals['95'],band=el('div','band');band.style.left=(i95.low*100)+'%';band.style.width=Math.max(0.6,(i95.high-i95.low)*100)+'%';sp.appendChild(band);
    hero.appendChild(el('p','note','The marked band is the 95% range for the true '+P.toLowerCase()+' chance in games like this: '+Math.round(i95.low*100)+'% to '+Math.round(i95.high*100)+'%.'))}
  if(r.detail)hero.appendChild(el('p','note',r.detail));
  if(r.fair_line!=null&&r.need>=0){const f=el('div','fair');f.appendChild(document.createTextNode('Break-even total for this game: '));f.appendChild(el('b',null,n1(r.fair_line)));
    f.appendChild(document.createTextNode('. That is where the model is 50/50. Your total of '+n1(r.line)+' is '+(Math.abs(r.line-r.fair_line)<0.25?'right on it.':n1(Math.abs(r.line-r.fair_line))+' '+(r.line>r.fair_line?'above':'below')+' it.')));hero.appendChild(f)}
  if(T.cutoff)cutoff(hero,sp,p,P,N);
  box.appendChild(hero);
  const subj=T.subject?'the chance of '+T.subject:'the win chance for the '+P.toLowerCase()+' team';
  if(T.cutoff)below(box,r,'Each row puts one halftime input back to its typical value, keeps your total the same, and shows how many percentage points '+subj+' moves because of what you entered instead.');
  else below(box,r,'Start from an average game ('+Math.round(r.baseline*100)+'% '+P.toLowerCase()+'). Each row shows how many percentage points that input, on its own, moves '+subj+'.');
  $('miniVal').textContent=P+' '+pc+'%';
}
/* movable cutoff: turns the percentage into a call, and shows what that cutoff did on games the model had not seen */
function cutoff(hero,sp,p,P,N){
  const C=meta.target.cutoff,tbl=meta.card.threshold_table||[],w=el('div','callbox'),h=el('div','fh'),lab=el('label',null,'Your cutoff for calling it '+P.toLowerCase());
  const num=el('input','num');num.type='number';num.inputMode='numeric';num.min=C.min*100;num.max=C.max*100;num.step=1;num.id='cutNum';lab.htmlFor='cutNum';
  const rng=el('input');rng.type='range';rng.min=C.min*100;rng.max=C.max*100;rng.step=1;rng.setAttribute('aria-label','Cutoff percent');
  const mark=el('div','cut');sp.appendChild(mark);
  const call=el('div','call'),trip=el('div','trip'),note=el('p','note');note.style.marginTop='10px';
  const pct=v=>Math.round(v*100)+'%';
  const set=(v,from)=>{v=Math.min(C.max*100,Math.max(C.min*100,Math.round(v)));cut=v/100;if(from!=='num')num.value=v;if(from!=='rng')rng.value=v;
    rng.style.setProperty('--p',((v-C.min*100)/((C.max-C.min)*100)*100)+'%');mark.style.left=v+'%';
    const over=p>=cut;call.replaceChildren(document.createTextNode('Call:'),el('span','pill '+(over?'ov':'un'),over?P:N),
      el('span','note',Math.round(p*100)+'% is '+(over?'at or above':'below')+' your '+v+'% cutoff'));
    const row=tbl.find(t=>Math.round(t.cutoff*100)===v);trip.replaceChildren();
    if(row){const cell=(big,txt)=>{const d=el('div');d.appendChild(el('b',null,big));d.appendChild(el('span',null,txt));trip.appendChild(d)};
      cell(pct(row.over_right),P.toLowerCase()+' calls that were right');cell(pct(row.under_right),N.toLowerCase()+' calls that were right');cell(pct(row.called_over),'of games called '+P.toLowerCase());
      note.textContent='At a '+v+'% cutoff the model was right on '+pct(row.accuracy)+' of games overall and caught '+pct(row.overs_caught)+' of the games that went '+P.toLowerCase()+'. Raise the cutoff and '+P.toLowerCase()+' calls get rarer but more reliable. '+(meta.card.threshold_note||'')}};
  rng.oninput=()=>set(parseFloat(rng.value),'rng');num.oninput=()=>{const v=parseFloat(num.value);if(!isNaN(v)&&v>=C.min*100&&v<=C.max*100)set(v,'num')};num.onblur=()=>{num.value=Math.round(cut*100)};
  h.appendChild(lab);h.appendChild(num);w.appendChild(h);w.appendChild(rng);w.appendChild(call);w.appendChild(trip);w.appendChild(note);hero.appendChild(w);
  set((cut??C.default)*100);
}
function renderCluster(r){
  const box=$('result');box.replaceChildren();const c=r.cluster,pr=c.profile,all=r.overall;
  const hero=el('div','card hero');hero.appendChild(el('p','lab','This halftime looks like'));
  hero.appendChild(el('div','tname',c.name));
  hero.appendChild(el('p','note','One of '+r.k+' game types. About '+Math.round(c.share*100)+'% of past games ('+pr.games.toLocaleString()+') are this type.'+(r.border?' Border case: the next type is almost as close.':'')));
  const trip=el('div','trip');const cell=(big,txt)=>{const d=el('div');d.appendChild(el('b',null,big));d.appendChild(el('span',null,txt));trip.appendChild(d)};
  cell(n1(pr.final_total),'avg final points (all games '+n1(all.final_total)+')');cell(Math.round(pr.home_win*100)+'%','home team won (all games '+Math.round(all.home_win*100)+'%)');
  cell(Math.round(pr.over*100)+'%','went over the pregame total');hero.appendChild(trip);
  const nt=el('p','note','How games of this type finished. The model never saw final scores; these were looked up after grouping.');nt.style.marginTop='10px';hero.appendChild(nt);
  box.appendChild(hero);
  const list=el('div','card blk');list.style.marginTop='16px';list.appendChild(el('h3',null,'How close you are to each type'));
  const ln=el('p','note','Distance from your inputs to the centre of each type, in standard deviations. Shorter is closer. Each row also shows that type’s average halftime score and how its games finished.');ln.style.marginBottom='10px';list.appendChild(ln);
  const mx=Math.max(...r.clusters.map(x=>x.distance));
  r.clusters.forEach((x,i)=>{const row=el('div','ctype'+(i?'':' me')),nm=el('div','nm',x.name);
    nm.appendChild(el('small',null,'Centre '+Math.round(x.centroid.home_h1_pts)+'–'+Math.round(x.centroid.away_h1_pts)+' at half, finishes '+n1(x.profile.final_total)+' pts, home wins '+Math.round(x.profile.home_win*100)+'%'));
    const tr=el('div','tr'),b=el('i');b.style.width=Math.max(4,x.distance/mx*100)+'%';tr.appendChild(b);row.appendChild(nm);row.appendChild(tr);row.appendChild(el('b',null,x.distance.toFixed(2)));list.appendChild(row)});
  box.appendChild(list);
  below(box,r,'How far each input sits from an average halftime, in standard deviations. Right of centre is above average.','What stands out about this halftime',v=>sg(v)+' SD');
  $('miniVal').textContent=c.name;
}
function render(r){
  ran=true;last=r;$('p-pred').classList.remove('stale');
  if(r.kind==='probability')return renderProb(r);
  if(r.kind==='cluster')return renderCluster(r);
  const u=meta.target.unit||'',box=$('result');box.replaceChildren();
  const hero=el('div','card hero');hero.appendChild(el('p','lab','Expected '+meta.target.label.toLowerCase()));
  const big=el('div','big',n1(r.prediction));big.appendChild(el('small',null,u));hero.appendChild(big);
  const i80=r.intervals['80'],i95=r.intervals['95'];
  let a=Math.min(i95.low,r.floor??i95.low),b=i95.high;
  if(r.compare){a=Math.min(a,r.compare.line);b=Math.max(b,r.compare.line)}
  const pad=(b-a)*0.06;a-=pad;b+=pad;const pos=v=>((v-a)/(b-a)*100)+'%',wid=(x,y)=>((y-x)/(b-a)*100)+'%';
  const g=el('div','rng');g.appendChild(el('div','trk'));
  const b95=el('div','b95');b95.style.left=pos(i95.low);b95.style.width=wid(i95.low,i95.high);g.appendChild(b95);
  const b80=el('div','b80');b80.style.left=pos(i80.low);b80.style.width=wid(i80.low,i80.high);g.appendChild(b80);
  if(r.floor!=null){const t=el('div','tick');t.style.left=pos(r.floor);g.appendChild(t)}
  if(r.compare){const t=el('div','tick ln');t.style.left=pos(r.compare.line);g.appendChild(t)}
  const pt=el('div','pt');pt.style.left=pos(r.prediction);g.appendChild(pt);hero.appendChild(g);
  const ends=el('div','ends');ends.appendChild(el('span',null,n0(a)));ends.appendChild(el('span',null,n0(b)));hero.appendChild(ends);
  const lg=el('div','legend');
  const item=(color,title,text,dashed)=>{const d=el('div'),s=el('span');const sw=el('i','sw');
    if(dashed){sw.style.width='0';sw.style.borderLeft='2px dashed '+color;sw.style.height='12px';sw.style.borderRadius='0'}else sw.style.background=color;
    s.appendChild(sw);s.appendChild(document.createTextNode(title));d.appendChild(s);d.appendChild(document.createTextNode(text));lg.appendChild(d)};
  item('rgba(88,166,255,.75)','Likely range (80%)',n0(i80.low)+' to '+n0(i80.high)+' '+u);
  item('rgba(88,166,255,.3)','Almost certain (95%)',n0(i95.low)+' to '+n0(i95.high)+' '+u);
  if(r.floor!=null)item('#8b949e',meta.floor.label.replace(/^./,c=>c.toUpperCase()),n1(r.floor)+' '+u,true);
  if(r.compare)item('#d29922','Line you entered',n1(r.compare.line)+' '+u,true);
  hero.appendChild(lg);
  if(r.compare){const c=r.compare,l=el('div','lean');
    l.textContent=Math.abs(c.gap)<1.5?'Right on the line. No real lean either way ('+Math.round(c.p_over*100)+'% chance of going over).'
      :'Model leans '+c.lean.toUpperCase()+' by '+n1(Math.abs(c.gap))+' '+u+'. About '+Math.round(c.p_over*100)+'% chance of going over.';
    hero.appendChild(l)}
  box.appendChild(hero);
  below(box,r,'Start from an average game ('+n1(r.baseline)+' '+u+'). Each row shows how many points your input adds or removes.');
  $('miniVal').textContent=n1(r.prediction)+' '+u;
}
async function run(user){
  const btn=$('dyno');btn.disabled=true;btn.textContent='Running';
  try{
    const body={inputs:vals};if(Object.keys(pvals).length)body.params=pvals;const lv=lineInput?parseFloat(lineInput.value):NaN;if(!isNaN(lv))body.line=lv;
    const r=await fetch('/api/models/'+SLUG+'/predict',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
    const j=await r.json();if(!r.ok)throw new Error(typeof j.detail==='string'?j.detail:'check the inputs and try again');render(j);
    if(user){tab('pred');if(!matchMedia('(min-width:980px)').matches)$('out').scrollIntoView({behavior:'smooth',block:'start'})}
  }catch(e){$('result').replaceChildren(el('p','empty','The model did not run: '+e.message+'. Press Dyno to try again.'));if(user)tab('pred')}
  btn.disabled=false;btn.textContent='Dyno';
}
fetch('/api/models/'+SLUG).then(r=>r.ok?r.json():Promise.reject()).then(m=>{meta=m;build();
  const qs=new URLSearchParams(location.search);
  let loaded=0;
  qs.forEach((v,k)=>{if(ctl[k]){const n=parseFloat(v);if(!isNaN(n)){ctl[k](n);loaded++}}});
  if(lineInput&&qs.has('compare')){const cv=parseFloat(qs.get('compare'));if(!isNaN(cv)){lineInput.value=cv;loaded++}}
  const gm=qs.get('game');
  if(gm){const fw=$('fromWatch');const msg=el('span');msg.appendChild(document.createTextNode('Pre-loaded pregame context for '));msg.appendChild(el('b',null,gm));
    if(loaded)msg.appendChild(document.createTextNode(' ('+loaded+' inputs set)'));
    const bk=el('a',null,'← Back to Why Watch');bk.href='/watch';fw.replaceChildren(msg,bk);fw.hidden=false}
  $('dyno').onclick=()=>run(true);
  $('mini').onclick=()=>{tab('pred');$('out').scrollIntoView({behavior:'smooth',block:'start'})};
  $('reset').onclick=()=>{meta.features.forEach(f=>ctl[f.name](f.default));(meta.controls||[]).forEach(c=>ctl[c.name](c.default));if(meta.target.cutoff)cut=meta.target.cutoff.default;if(lineInput)lineInput.value='';run(false)};
  run(false);
}).catch(()=>{$('result').replaceChildren(el('p','empty','Could not load this model. Refresh to try again.'))});
</script></body></html>"""

NCR = HEAD.replace("__TITLE__", "NCR Classifier · ddyno") + """
<header class="top"><a class="brand" href="/"><i></i>ddyno</a><span class="crumb">Manufacturing</span><nav class="nav" aria-label="Primary"><a href="/" class="on">Models</a><a href="/watch">Why Watch</a><a href="/matchups">Matchups</a><a href="/efficiency">Efficiency</a></nav></header>
<div class="wrap" style="max-width:820px">
<div class="mhead"><p class="eyebrow">Manufacturing</p><h1 class="title">NCR Classifier</h1>
<p class="lede">Paste a non-conformance description and get the likely flaw category. Demo model: TF-IDF and logistic regression trained on a small synthetic set.</p></div>
<label class="sech" for="t">Description</label>
<textarea id="t" placeholder="For example: bore diameter oversize after final grind"></textarea>
<div style="display:flex;gap:12px;margin:14px 0 26px"><button class="btn" id="go" type="button">Classify</button></div>
<div id="out"></div>
<div class="sech" style="margin-top:26px"><span>Try an example</span></div>
<div class="rows" id="ex"></div>
</div>
<script>
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
const ex=["scratches on sealing surface","missing washer during final assembly","calibration sticker expired on gauge","porosity found in casting"];
const t=document.getElementById('t'),out=document.getElementById('out'),go=document.getElementById('go');
ex.forEach(s=>{const b=el('button','ex',s);b.type='button';b.onclick=()=>{t.value=s;run()};document.getElementById('ex').appendChild(b)});
async function run(){
  if(t.value.trim().length<3){out.replaceChildren(el('p','note','Enter at least a few words to classify.'));return}
  go.disabled=true;go.textContent='Classifying';
  try{
    const r=await fetch('/api/classify',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:t.value})});
    if(!r.ok)throw new Error(r.status);
    const {predictions}=await r.json();const card=el('div','card blk');card.appendChild(el('h3',null,'Most likely categories'));
    predictions.forEach((p,i)=>{const d=el('div','rank'+(i?'':' me'));d.style.gridTemplateColumns='minmax(0,1fr) minmax(72px,1fr) auto';d.appendChild(el('span',null,p.label));
      const tr=el('div','tr'),b=el('i');b.style.width=(p.score*100)+'%';tr.appendChild(b);d.appendChild(tr);d.appendChild(el('b',null,(p.score*100).toFixed(1)+'%'));card.appendChild(d)});
    out.replaceChildren(card);
  }catch(e){out.replaceChildren(el('p','note','Could not classify that text. Try again.'))}
  go.disabled=false;go.textContent='Classify';
}
go.onclick=run;
</script></body></html>"""

WATCH = HEAD.replace("__TITLE__", "Why Watch · ddyno") + """
<header class="top"><a class="brand" href="/"><i></i>ddyno</a><span class="crumb">Why Watch</span><nav class="nav" aria-label="Primary"><a href="/">Models</a><a href="/watch" class="on">Why Watch</a><a href="/matchups">Matchups</a><a href="/efficiency">Efficiency</a></nav></header>
<div class="wrap">
<div class="whead">
  <div>
    <p class="eyebrow" id="eyebrow">NFL Slate Guide</p>
    <h1 class="title">Why Watch<span id="subcount">Loading slate</span></h1>
    <p class="lede">What makes a game compelling, how each outcome shifts the season, and how accurately Why Watch diagnoses games.</p>
    <div class="seg wtabs" role="tablist" aria-label="Why Watch views">
      <button role="tab" id="wt-slate" aria-selected="true" aria-controls="p-slate" type="button">Weekly Slate</button>
      <button role="tab" id="wt-track" aria-selected="false" aria-controls="p-track" type="button">Track Record</button>
    </div>
  </div>
  <div class="wweek" id="wkWrap"><label for="wkSel">Week</label><select class="wsel" id="wkSel" aria-label="Select NFL week"></select></div>
</div>
<div class="pane" id="p-slate" role="tabpanel" aria-labelledby="wt-slate">
  <div class="tools">
    <input class="search" id="wq" type="search" placeholder="Search team, QB, or scheme" aria-label="Search games">
    <div class="seg" id="wtags" role="group" aria-label="Filter games"></div>
  </div>
  <div class="watchcols">
    <section class="wslate" aria-label="Ranked games"><div class="sech"><span id="slateHead">Games ranked by interest</span><span id="slateCount"></span></div><div class="rows" id="wlist"></div></section>
    <article class="wdetail" id="wdetail" aria-live="polite"><div class="card blk"><p class="empty">Loading game breakdown.</p></div></article>
  </div>
</div>
<div class="pane" id="p-track" role="tabpanel" aria-labelledby="wt-track" hidden>
  <div id="trackRoot"><div class="card blk" style="margin-top:20px"><p class="empty">Loading Why Watch verification track record.</p></div></div>
</div>
<footer id="wfoot">Playoff, division, and draft-order implications are estimated by simulating the remaining regular-season schedule from nflverse data.</footer>
</div>
<div class="smodal" id="smodal" role="dialog" aria-modal="true" aria-labelledby="smodalTitle" hidden><div class="ssheet" id="ssheet"></div></div>
<script>__FIGJS__</script>
<script>
const SCHEMES=__SCHEMES__;
const $=id=>document.getElementById(id);
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
const NS='http://www.w3.org/2000/svg';
const sv=(n,at,tx)=>{const e=document.createElementNS(NS,n);for(const k in at)e.setAttribute(k,at[k]);if(tx!=null)e.textContent=tx;return e};
const luma=h=>{const r=parseInt(h.slice(1,3),16),g=parseInt(h.slice(3,5),16),b=parseInt(h.slice(5,7),16);return .299*r+.587*g+.114*b};
const TCOL=tm=>{const p=Sideline.TEAM[tm];if(!p)return '#58a6ff';return luma(p[0])<40?p[1]:p[0]};
const dot=tm=>{const s=el('i','tdot');s.style.background=TCOL(tm);return s};
const tierCls=t=>t==='Must Watch'?'must':t==='Strong Watch'?'strong':t==='Intriguing'?'mid':'flat';
const sg0=v=>(v>0?'+':v<0?'−':'')+Math.abs(Math.round(v));
const wide=()=>matchMedia('(min-width:980px)').matches;
const FILTERS=['All','High Leverage','Toss-ups','Shootouts','Divisional','Primetime'];
let slate=null,tag='All',selId=null,branch='home';

/* Playbook & Live Matchup Chalkboard SVG Renderer */
let svgUid=0;
function drawPlaybookSVG(diag,side,opts){
  opts=opts||{};
  const uid=++svgUid;
  const offCol=opts.offCol||'#58a6ff';
  const defCol=opts.defCol||'#ff7b72';
  const both=side==='both';
  const s=sv('svg',{viewBox:'0 0 360 210',role:'img','aria-label':opts.aria||'Formation and play diagram'});
  const defs=sv('defs',{});
  const mkArrow=(k,col)=>{
    const id='ar-'+uid+'-'+k;
    const m=sv('marker',{id,viewBox:'0 0 10 10',refX:'7',refY:'5',markerWidth:'5.5',markerHeight:'5.5',orient:'auto-start-reverse'});
    m.appendChild(sv('path',{d:'M1,1.5 L9,5 L1,8.5 Z',fill:col}));
    defs.appendChild(m);
    return 'url(#'+id+')';
  };
  const mPri=mkArrow('pri','#f2c14e'),mRt=mkArrow('rt',offCol),mFk=mkArrow('fk','#f0883e'),mBlz=mkArrow('blz',defCol),mDrp=mkArrow('drp',both?defCol:'#79c0ff');
  s.appendChild(defs);

  /* Turf stripes + yard lines + sideline yard numbers + hash marks + LOS */
  s.appendChild(sv('rect',{x:0,y:0,width:360,height:210,fill:'#0f1d17'}));
  for(let y=22;y<202;y+=40)s.appendChild(sv('rect',{x:0,y,width:360,height:20,fill:'#13241c'}));
  const yLbl={42:'20',82:'10',162:'10'};
  for(let y=22;y<=182;y+=20){
    s.appendChild(sv('line',{x1:10,y1:y,x2:350,y2:y,stroke:'rgba(230,237,243,.09)','stroke-width':'1'}));
    s.appendChild(sv('line',{x1:130,y1:y-3,x2:130,y2:y+3,stroke:'rgba(230,237,243,.16)','stroke-width':'1'}));
    s.appendChild(sv('line',{x1:230,y1:y-3,x2:230,y2:y+3,stroke:'rgba(230,237,243,.16)','stroke-width':'1'}));
    if(yLbl[y]){
      s.appendChild(sv('text',{x:16,y:y-3,fill:'rgba(230,237,243,.17)','font-size':'7.5','font-weight':'700'},yLbl[y]));
      s.appendChild(sv('text',{x:344,y:y-3,fill:'rgba(230,237,243,.17)','font-size':'7.5','font-weight':'700','text-anchor':'end'},yLbl[y]));
    }
  }
  s.appendChild(sv('line',{x1:10,y1:122,x2:350,y2:122,stroke:'rgba(230,237,243,.36)','stroke-width':'1.4','stroke-dasharray':'5 4'}));
  s.appendChild(sv('text',{x:14,y:118,fill:'rgba(230,237,243,.45)','font-size':'7.5','font-weight':'700'},'LOS'));

  /* Coverage zones (if any) */
  (diag.zones||[]).forEach(z=>{
    s.appendChild(sv('ellipse',{cx:z.cx,cy:z.cy,rx:z.rx,ry:z.ry,fill:both?defCol:'rgba(88,166,255,.14)','fill-opacity':both?'0.12':'1',stroke:both?defCol:'rgba(121,192,255,.45)','stroke-opacity':both?'0.42':'1','stroke-width':'1.1','stroke-dasharray':'4 3'}));
    if(z.lbl)s.appendChild(sv('text',{x:z.cx,y:z.cy+3,fill:'rgba(230,237,243,.78)','font-size':'8','font-weight':'700','text-anchor':'middle'},z.lbl));
  });

  /* Routes, blocks, fakes, blitzes, and drops */
  const RSTYLE={
    primary:{col:'#f2c14e',w:'2.5',mark:mPri,phase:2},
    route:{col:offCol,w:'1.9',mark:mRt,phase:2},
    fake:{col:'#f0883e',w:'1.7',dash:'4 3',mark:mFk,phase:0},
    block:{col:'#3fb950',w:'1.8',phase:1},
    blitz:{col:defCol,w:'2.2',mark:mBlz,phase:1},
    drop:{col:both?defCol:'#79c0ff',w:'1.6',dash:'4 3',mark:mDrp,phase:1},
  };
  let priEnd=null;
  (diag.routes||[]).forEach(r=>{
    const st=RSTYLE[r.kind]||RSTYLE.route;
    const pts=r.pts||[];if(pts.length<2)return;
    const d='M'+pts.map(p=>p[0]+','+p[1]).join(' L');
    const at={d,fill:'none',stroke:st.col,'stroke-width':st.w,'stroke-linecap':'round','stroke-linejoin':'round','data-phase':String(st.phase),'data-dashed':st.dash?'1':'0'};
    if(st.dash)at['stroke-dasharray']=st.dash;
    if(st.mark)at['marker-end']=st.mark;
    if(both&&(r.kind==='drop'))at['stroke-opacity']='0.7';
    const p=sv('path',at);p.classList.add('s-anim-path');
    s.appendChild(p);
    if(r.kind==='primary')priEnd=pts[pts.length-1];
    if(r.kind==='block'){
      const p1=pts[pts.length-2],p2=pts[pts.length-1],ang=Math.atan2(p2[1]-p1[1],p2[0]-p1[0])+Math.PI/2;
      const dx=Math.cos(ang)*5,dy=Math.sin(ang)*5;
      s.appendChild(sv('line',{x1:p2[0]-dx,y1:p2[1]-dy,x2:p2[0]+dx,y2:p2[1]+dy,stroke:st.col,'stroke-width':'2','stroke-linecap':'round'}));
    }
  });
  if(priEnd){
    const pulse=sv('circle',{cx:priEnd[0],cy:priEnd[1],r:'5','class':'s-pulse'});
    s.appendChild(pulse);
  }

  /* Defense players */
  const defFocus=side==='defense'||both;
  (diag.def||[]).forEach(([x,y,lbl])=>{
    s.appendChild(sv('circle',{cx:x,cy:y,r:defFocus?'8.2':'7',fill:defFocus?'rgba(16,22,28,.92)':'rgba(22,27,34,.85)',stroke:defFocus?defCol:'rgba(230,237,243,.38)','stroke-width':defFocus?'1.8':'1.1'}));
    s.appendChild(sv('text',{x,y:y+2.5,fill:defFocus?'#f0f6fc':'rgba(230,237,243,.58)','font-size':defFocus?'6.5':'6','font-weight':'700','text-anchor':'middle'},lbl));
  });

  /* Offense players */
  const offFocus=side==='offense'||both;
  (diag.off||[]).forEach(([x,y,lbl,kind])=>{
    if(kind==='ol'){
      s.appendChild(sv('rect',{x:x-6.5,y:y-6.5,width:13,height:13,rx:lbl==='C'?'1.5':'3',fill:offFocus?'rgba(16,24,34,.92)':'rgba(22,27,34,.8)',stroke:offFocus?offCol:'rgba(230,237,243,.34)','stroke-width':offFocus?'1.6':'1.1'}));
    }else{
      const fill=offFocus?(kind==='qb'?'#1c2e42':'rgba(16,24,34,.92)'):'rgba(22,27,34,.8)';
      const stk=offFocus?(kind==='qb'?'#f2c14e':offCol):'rgba(230,237,243,.34)';
      s.appendChild(sv('circle',{cx:x,cy:y,r:offFocus?'8.2':'7',fill,stroke:stk,'stroke-width':offFocus?'1.8':'1.1'}));
      if(kind==='qb'&&offFocus){
        s.appendChild(sv('ellipse',{cx:x+8,cy:y-5,rx:3.4,ry:2.1,fill:'#b86b2b',stroke:'#f5deb3','stroke-width':'0.7',transform:'rotate(-28 '+(x+8)+' '+(y-5)+')'}));
      }
    }
    s.appendChild(sv('text',{x,y:y+2.5,fill:offFocus?'#e6edf3':'rgba(230,237,243,.55)','font-size':offFocus?'6.4':'5.8','font-weight':'700','text-anchor':'middle'},lbl));
  });
  return s;
}

function animateSnap(svg){
  const paths=[...svg.querySelectorAll('.s-anim-path')];
  paths.forEach(p=>{
    const phase=Number(p.getAttribute('data-phase')||0);
    const delay=(phase*0.08).toFixed(2)+'s';
    p.style.animation='none';
    if(p.getAttribute('data-dashed')==='1'){
      p.style.opacity='0.05';
      void p.getBoundingClientRect();
      p.style.transition='opacity .45s ease-out '+delay;
      p.style.opacity='';
    }else{
      const len=Math.ceil(p.getTotalLength()||80);
      p.style.strokeDasharray=String(len);
      p.style.strokeDashoffset=String(len);
      void p.getBoundingClientRect();
      p.style.animation='snapDraw .58s ease-out '+delay+' forwards';
    }
  });
  const pulse=svg.querySelector('.s-pulse');
  if(pulse){
    pulse.classList.remove('go');
    setTimeout(()=>{pulse.classList.add('go')},620);
  }
}

function buildMatchupBoard(offScheme,defScheme,offTeam,defTeam){
  const osc=SCHEMES[offScheme],dsc=SCHEMES[defScheme];
  if(!osc||!dsc||!osc.diagram||!dsc.diagram)return null;
  const merged={
    off:osc.diagram.off||[],
    def:dsc.diagram.def||[],
    routes:[...(osc.diagram.routes||[]),...(dsc.diagram.routes||[])],
    zones:dsc.diagram.zones||[],
  };
  const wrap=el('div','mboard');
  const bar=el('div','mboard-bar');
  const leg=el('div','mleg');
  const s1=el('span');s1.appendChild(dot(offTeam));s1.appendChild(el('b',null,offTeam));s1.appendChild(document.createTextNode(' '+(osc.formation||'').split('·')[0].trim()));
  const s2=el('span');s2.appendChild(dot(defTeam));s2.appendChild(el('b',null,defTeam));s2.appendChild(document.createTextNode(' '+(dsc.formation||'').split('·')[0].trim()));
  leg.appendChild(s1);leg.appendChild(el('span',null,'vs'));leg.appendChild(s2);
  bar.appendChild(leg);
  const svg=drawPlaybookSVG(merged,'both',{offCol:TCOL(offTeam),defCol:TCOL(defTeam),aria:offTeam+' '+offScheme+' vs '+defTeam+' '+defScheme});
  const play=el('button','splay-btn','▶ Play snap');play.type='button';
  play.onclick=()=>animateSnap(svg);
  bar.appendChild(play);
  wrap.appendChild(bar);wrap.appendChild(svg);
  return wrap;
}

function closeScheme(){
  $('smodal').hidden=true;
  document.body.style.overflow='';
}
function openScheme(name){
  const sc=SCHEMES[name];if(!sc)return;
  const sh=$('ssheet');sh.replaceChildren();
  const hd=el('div','shead'),hl=el('div');
  const ey=el('p','eyebrow',sc.side==='offense'?'Offensive Scheme Playbook':'Defensive Scheme Playbook');
  if(sc.side==='defense')ey.style.color='var(--down)';
  hl.appendChild(ey);
  const h2=el('h2',null,name);h2.id='smodalTitle';hl.appendChild(h2);
  hl.appendChild(el('p','stag',sc.tagline));
  hd.appendChild(hl);
  const cb=el('button','sclose','✕');cb.type='button';cb.setAttribute('aria-label','Close playbook');cb.onclick=closeScheme;
  hd.appendChild(cb);sh.appendChild(hd);

  if(sc.diagram){
    const bd=el('div','sboard');
    const svg=drawPlaybookSVG(sc.diagram,sc.side);
    bd.appendChild(svg);sh.appendChild(bd);
    const cap=el('div','sform-cap');
    cap.appendChild(el('span',null,sc.formation));
    const capRt=el('span','sleg');
    const addL=(col,txt,dash)=>{const sp=el('span'),i=el('i');i.style.background=dash?'none':col;if(dash)i.style.borderTop='2px dashed '+col;sp.appendChild(i);sp.appendChild(document.createTextNode(txt));capRt.appendChild(sp)};
    if(sc.side==='offense'){addL('#f2c14e','Key target');addL('#58a6ff','Route');addL('#f0883e','Motion / fake',true);addL('#3fb950','Block')}
    else{addL('#ff7b72','Rush / blitz');addL('#79c0ff','Zone / drop',true)}
    const play=el('button','splay-btn','▶ Play snap');play.type='button';play.onclick=()=>animateSnap(svg);
    capRt.appendChild(play);
    cap.appendChild(capRt);sh.appendChild(cap);
  }

  /* Live 2026 Track Record verification stats for this scheme (when loaded) */
  const sp=trackData&&trackData.scheme_profiles&&trackData.scheme_profiles[name];
  if(sp){
    const pf=el('div','sperf');
    pf.appendChild(el('h4',null,trackData.season+' verified performance ('+sp.games+' games)'));
    const kpis=el('div','sperf-kpis');
    const mkK=(l,v)=>{const d=el('div','sperf-k');d.appendChild(el('span',null,l));d.appendChild(el('b',null,v));kpis.appendChild(d)};
    mkK('Scheme held',sp.hold_pct.toFixed(0)+'%');
    mkK('Win rate',sp.win_pct.toFixed(0)+'%');
    mkK(sp.side==='offense'?'Avg EPA/pl':'EPA allowed',(sp.avg_epa>0?'+':'')+sp.avg_epa.toFixed(2));
    mkK(sp.side==='offense'?'Avg PPG':'PPG allowed',sp.avg_pts.toFixed(1));
    pf.appendChild(kpis);
    if(sp.best_vs||sp.toughest_vs){
      const mr=el('div','sperf-match');
      if(sp.best_vs){
        const s=el('span');s.appendChild(el('b',null,'Best vs: '));
        s.appendChild(schemeBtn(sp.best_vs.scheme,sp.best_vs.scheme,'scheme-link'));
        s.appendChild(document.createTextNode(' ('+(sp.best_vs.avg_epa>0?'+':'')+sp.best_vs.avg_epa.toFixed(2)+' EPA, '+sp.best_vs.games+'g)'));
        mr.appendChild(s);
      }
      if(sp.toughest_vs){
        const s=el('span');s.appendChild(el('b',null,'Toughest vs: '));
        s.appendChild(schemeBtn(sp.toughest_vs.scheme,sp.toughest_vs.scheme,'scheme-link'));
        s.appendChild(document.createTextNode(' ('+(sp.toughest_vs.avg_epa>0?'+':'')+sp.toughest_vs.avg_epa.toFixed(2)+' EPA, '+sp.toughest_vs.games+'g)'));
        mr.appendChild(s);
      }
      pf.appendChild(mr);
    }
    sh.appendChild(pf);
  }

  const s1=el('div','ssec');s1.appendChild(el('h4',null,'What this scheme entails'));s1.appendChild(el('p',null,sc.entails));sh.appendChild(s1);
  const ex=el('div','sexample');ex.appendChild(el('h4',null,'How a play unfolds (example)'));ex.appendChild(el('p',null,sc.example));sh.appendChild(ex);
  const gr=el('div','sgrid');
  const b1=el('div','sbox ok');b1.appendChild(el('b',null,'When it works'));b1.appendChild(el('p',null,sc.works_when));gr.appendChild(b1);
  const b2=el('div','sbox cnt');b2.appendChild(el('b',null,'How opponents counter it'));b2.appendChild(el('p',null,sc.counter));gr.appendChild(b2);
  sh.appendChild(gr);

  $('smodal').hidden=false;
  document.body.style.overflow='hidden';
  cb.focus();
}
function schemeBtn(name,label,cls){
  if(!SCHEMES[name])return el('span',cls,label);
  const b=el('button',cls);b.type='button';
  b.appendChild(document.createTextNode(label));
  if(cls==='wscheme')b.appendChild(el('span','sinfo','?'));
  b.title='Tap for '+name+' explanation, on-field example, and formation diagram';
  b.onclick=e=>{e.stopPropagation();openScheme(name)};
  return b;
}
$('smodal').onclick=e=>{if(e.target===$('smodal'))closeScheme()};
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!$('smodal').hidden)closeScheme()});

function slotLabel(g){
  if(g.finished)return 'Final · '+g.away.team+' '+g.away.score+'–'+g.home.score+' '+g.home.team;
  return (g.weekday?g.weekday.slice(0,3)+' ':'')+(g.gametime?g.gametime+' ET':'TBD');
}
function filtered(){
  if(!slate)return [];
  const q=$('wq').value.trim().toLowerCase();
  return slate.games.filter(g=>{
    if(tag!=='All'&&!(g.tags||[]).includes(tag))return false;
    if(!q)return true;
    const hay=[g.away.team,g.away.city,g.away.name,g.away.qb,g.away.off_scheme||'',g.away.def_scheme||'',g.home.team,g.home.city,g.home.name,g.home.qb,g.home.off_scheme||'',g.home.def_scheme||'',g.hook,(g.tags||[]).join(' ')].join(' ').toLowerCase();
    return hay.includes(q);
  });
}
function drawFilters(){
  $('wtags').replaceChildren(...FILTERS.map(f=>{
    const b=el('button',null,f);b.type='button';b.setAttribute('aria-pressed',f===tag);
    b.onclick=()=>{tag=f;drawList()};return b;
  }));
}
function drawList(){
  drawFilters();
  const list=$('wlist'),gs=filtered();
  $('slateCount').textContent=gs.length+(gs.length===1?' game':' games');
  list.replaceChildren();
  if(!gs.length){
    const e=el('p','empty','No games match that filter.');
    const b=el('button','btn ghost','Clear filter');b.type='button';b.onclick=()=>{$('wq').value='';tag='All';drawList()};
    list.appendChild(e);list.appendChild(b);return;
  }
  if(!gs.some(g=>g.game_id===selId))selId=gs[0].game_id;
  gs.forEach(g=>{
    const b=el('button','wrow'+(g.game_id===selId?' sel':''));b.type='button';b.dataset.id=g.game_id;
    b.appendChild(el('span','wrank','#'+g.rank));
    const mid=el('div');
    const mt=el('div','wmatch');
    mt.appendChild(dot(g.away.team));mt.appendChild(document.createTextNode(g.away.team));
    mt.appendChild(el('span','rec',g.away.record));
    mt.appendChild(el('span','rec','@'));
    mt.appendChild(dot(g.home.team));mt.appendChild(document.createTextNode(g.home.team));
    mt.appendChild(el('span','rec',g.home.record));
    mid.appendChild(mt);
    const lineBits=[slotLabel(g),g.spread_label];
    if(g.total_line!=null)lineBits.push('O/U '+g.total_line);
    mid.appendChild(el('div','wmeta',lineBits.join(' · ')));
    mid.appendChild(el('p','whook',g.hook));
    b.appendChild(mid);
    const rt=el('div','wscore');
    const sc=el('div','sc',String(g.interest_score));sc.appendChild(el('small',null,'/100'));rt.appendChild(sc);
    rt.appendChild(el('span','pill '+tierCls(g.tier),g.tier));
    const lev=g.drivers&&g.drivers[0]?g.drivers[0].value:'';
    if(lev)rt.appendChild(el('span','wlev',lev));
    b.appendChild(rt);
    b.onclick=()=>{
      selId=g.game_id;branch='home';
      document.querySelectorAll('.wrow').forEach(r=>r.classList.toggle('sel',r.dataset.id===selId));
      drawDetail();
      if(!wide())$('wdetail').scrollIntoView({behavior:'smooth',block:'start'});
    };
    list.appendChild(b);
  });
  drawDetail();
}
function metricRow(label,baseVal,afterVal,deltaVal){
  const r=el('div','wmetric');
  r.appendChild(el('span','ml',label));
  const mv=el('span','mv');
  mv.appendChild(el('s',null,Math.round(baseVal)+'% →'));
  mv.appendChild(document.createTextNode(Math.round(afterVal)+'%'));
  r.appendChild(mv);
  const tiny=Math.abs(deltaVal)<0.5;
  r.appendChild(el('span','pill '+(tiny?'flat':deltaVal>0?'up':'dn'),tiny?'0 pts':sg0(deltaVal)+' pts'));
  return r;
}
function drawDetail(){
  const box=$('wdetail');
  const g=slate&&slate.games.find(x=>x.game_id===selId);
  if(!g){box.replaceChildren(el('div','card blk',null));return}
  box.replaceChildren();

  /* 1. Matchup Hero Banner */
  const hero=el('section','card wbanner');
  const top=el('div','wbanner-top');
  const lt=el('div','wteams');
  lt.appendChild(el('p','eyebrow','Rank #'+g.rank+' of '+slate.games.length+' · Week '+g.week));
  lt.appendChild(el('h2',null,g.away.city+' '+g.away.name+' @ '+g.home.city+' '+g.home.name));
  const subBits=[slotLabel(g),g.stadium||g.home.city,g.spread_label];
  if(g.total_line!=null)subBits.push('Total '+g.total_line);
  lt.appendChild(el('p','wsub',subBits.join(' · ')));
  top.appendChild(lt);
  const rt=el('div','wscore-big');
  const big=el('div','big',String(g.interest_score));big.appendChild(el('small',null,'/100'));rt.appendChild(big);
  rt.appendChild(el('span','pill '+tierCls(g.tier),g.tier));
  top.appendChild(rt);
  hero.appendChild(top);

  if((g.tags||[]).length){
    const tg=el('div','wtags');g.tags.forEach(t=>tg.appendChild(el('span','wtag',t)));hero.appendChild(tg);
  }
  if(g.finished){
    hero.appendChild(el('div','wfinal','Final Score: '+g.away.team+' '+g.away.score+' — '+g.home.team+' '+g.home.score));
  }else{
    const duo=el('div','duo');duo.style.marginTop='14px';
    const d1=el('div'),s1=el('span');s1.appendChild(dot(g.away.team));s1.appendChild(document.createTextNode(g.away.team+' implied win'));d1.appendChild(s1);d1.appendChild(el('b',null,g.away_win_prob+'%'));
    const d2=el('div','r'),s2=el('span');s2.appendChild(document.createTextNode(g.home.team+' implied win'));s2.appendChild(dot(g.home.team));d2.appendChild(s2);d2.appendChild(el('b',null,g.home_win_prob+'%'));
    duo.appendChild(d1);duo.appendChild(d2);hero.appendChild(duo);
    const sp=el('div','split'),bar=el('i');bar.style.width=g.away_win_prob+'%';bar.style.background=TCOL(g.away.team);sp.style.background=TCOL(g.home.team);sp.appendChild(bar);hero.appendChild(sp);
  }

  const vs=el('div','wversus');
  [g.away,g.home].forEach((tm,idx)=>{
    const card=el('div','wside'),sh=el('div','sh');
    sh.appendChild(dot(tm.team));sh.appendChild(document.createTextNode(tm.team+' ('+tm.record+')'));
    sh.appendChild(el('small',null,(idx?'Home':'Away')+' · '+tm.div));
    card.appendChild(sh);
    const rks=el('div','sranks');
    const mkRk=(lbl,ix,num,sub)=>{
      const s=el('span','srank');
      s.title='NFL Index: 100 = league avg (+15 = 1 SD above avg)';
      s.appendChild(document.createTextNode(lbl+' '));
      if(ix!=null){
        const ic=ix>=112?' up':ix<=88?' dn':'';
        s.appendChild(el('b','widx'+ic,String(ix)));
        s.appendChild(el('span',null,' (#'+num+' · '+sub+')'));
      }else{
        s.appendChild(document.createTextNode('#'+num+' '));
        s.appendChild(el('span',null,'('+sub+')'));
      }
      return s;
    };
    rks.appendChild(mkRk('Off',tm.off_index,tm.off_rank,tm.ppg+' PPG'));
    rks.appendChild(mkRk('Def',tm.def_index,tm.def_rank,tm.papg+' PA'));
    card.appendChild(rks);
    const m1=[];
    if(tm.qb)m1.push('QB '+tm.qb);
    if(tm.coach)m1.push('HC '+tm.coach);
    if(m1.length)card.appendChild(el('div','sm',m1.join(' · ')));
    const m2=['Playoff '+Math.round(tm.playoff_pct)+'%','Div '+Math.round(tm.div_pct)+'%'];
    if(tm.streak&&tm.streak!=='—')m2.push('Streak '+tm.streak);
    if(tm.rest)m2.push(tm.rest+'d rest');
    card.appendChild(el('div','sm',m2.join(' · ')));
    vs.appendChild(card);
  });
  hero.appendChild(vs);
  box.appendChild(hero);

  /* 2. Why It's Interesting (The Stakes, Coach Breakdown + Drivers) */
  const why=el('section','card blk');
  why.appendChild(el('h3',null,'Why this game is worth watching'));
  const notes=el('div','wnotes');
  (g.why_watch||[]).forEach(n=>{
    const d=el('div','wnote');d.appendChild(el('b',null,n.label));
    const ls=(n.lines&&n.lines.length)?n.lines:[n.text];
    ls.forEach(line=>d.appendChild(el('p',null,line)));
    notes.appendChild(d);
  });
  why.appendChild(notes);
  const dh=el('p','note','Interest score breakdown ('+g.interest_score+' / 100 across five measurable factors):');dh.style.marginBottom='8px';why.appendChild(dh);
  (g.drivers||[]).forEach(d=>{
    const r=el('div','wdrv');
    const nm=el('div',null,d.label);nm.appendChild(el('small',null,d.value));r.appendChild(nm);
    const tr=el('div','tr'),i=el('i');i.style.width=Math.max(3,Math.min(100,d.points/d.max*100))+'%';
    if(d.id==='leverage')i.style.background='var(--up)';
    else if(d.id==='pace')i.style.background='var(--down)';
    tr.appendChild(i);r.appendChild(tr);
    const pt=el('div','pts',d.points.toFixed(1));pt.appendChild(el('span',null,'/'+d.max));r.appendChild(pt);
    why.appendChild(r);
  });
  box.appendChild(why);

  /* 3. Matchup & Play Style (Schemes, NFL-Normalized Matchup Metrics, Analytical Clash, Track Record, Hidden Edges) */
  if((g.style_matchups||[]).length){
    const posPct=v=>Math.max(4,Math.min(96,((v-55)/90)*100));
    const fmtDelta=d=>d>0?'+'+d:String(d);
    const deltaCls=d=>d>=10?' up':d<=-10?' dn':'';
    const clashTile=(lbl,lt,li,ld,lRaw,rt,ri,rd,rRaw,kind,edgeTeam,edgeLbl)=>{
      const box=el('div','wclash');
      const chd=el('div','wclash-hd');
      chd.appendChild(el('span','wclash-lbl',lbl));
      const pCls=kind==='off'||kind==='elite'?'up':(kind==='def'||kind==='away'||kind==='home')?'strong':'flat';
      chd.appendChild(el('span','pill '+pCls,edgeLbl));
      box.appendChild(chd);

      /* Dual-marker NFL Baseline Ruler: 55..145 with 100 = NFL avg at exact center */
      const ruler=el('div','wruler');
      ruler.title='NFL Index scale: 100 = NFL avg (+15 = 1 SD above avg). Farther right = stronger unit.';
      ruler.appendChild(el('div','wruler-track'));
      const pL=posPct(li),pR=posPct(ri);
      const gap=el('div','wruler-gap');
      gap.style.left=Math.min(pL,pR)+'%';
      gap.style.width=Math.max(0.8,Math.abs(pL-pR))+'%';
      gap.style.background=edgeTeam?TCOL(edgeTeam):'var(--line)';
      ruler.appendChild(gap);
      ruler.appendChild(el('div','wruler-mid'));
      const close=Math.abs(pL-pR)<5;
      const dL=el('span','wruler-dot');dL.style.left=pL+'%';dL.style.background=TCOL(lt);
      if(close)dL.style.top='7px';
      if(li>=ri)dL.style.zIndex='2';
      const dR=el('span','wruler-dot');dR.style.left=pR+'%';dR.style.background=TCOL(rt);
      if(close)dR.style.top='13px';
      if(ri>li)dR.style.zIndex='2';
      ruler.appendChild(dL);ruler.appendChild(dR);
      box.appendChild(ruler);

      const vals=el('div','wclash-vals');
      const sL=el('div','wclash-side'),nL=el('div','wclash-num');
      nL.appendChild(dot(lt));nL.appendChild(document.createTextNode(lt+' '+li));
      nL.appendChild(el('span','wdelta'+deltaCls(ld),fmtDelta(ld)));
      sL.appendChild(nL);if(lRaw)sL.appendChild(el('div','wclash-sub',lRaw));
      const sR=el('div','wclash-side r'),nR=el('div','wclash-num');
      nR.appendChild(el('span','wdelta'+deltaCls(rd),fmtDelta(rd)));
      nR.appendChild(document.createTextNode(ri+' '+rt));nR.appendChild(dot(rt));
      sR.appendChild(nR);if(rRaw)sR.appendChild(el('div','wclash-sub',rRaw));
      vals.appendChild(sL);vals.appendChild(sR);box.appendChild(vals);
      return box;
    };
    const stSec=el('section','card blk');
    stSec.appendChild(el('h3',null,'Matchup & play style'));
    stSec.appendChild(el('p','note','Tap any scheme pill for its playbook breakdown, on-field example, and formation graphic.'));
    const leg=el('div','wscale-leg');
    leg.appendChild(el('b',null,'NFL Index'));
    leg.appendChild(el('span',null,'100 = NFL avg'));
    leg.appendChild(el('span','up','115+ Strong'));
    leg.appendChild(el('span','dn','85− Below avg'));
    leg.appendChild(el('span',null,'Higher is always better for that unit (distance = matchup edge)'));
    stSec.appendChild(leg);
    const slist=el('div','wstyles');
    g.style_matchups.forEach(m=>{
      const c=el('div','wstyle');
      const hd=el('div','wstyle-hd'),h4=el('h4');
      h4.appendChild(dot(m.off_team));h4.appendChild(document.createTextNode(m.title));
      hd.appendChild(h4);
      const rtHd=el('div','wstyle-rt');
      if(m.off_idx!=null&&m.def_idx!=null){
        const ix=el('span','wstyle-idx');
        ix.appendChild(document.createTextNode('Off '));ix.appendChild(el('b',null,String(m.off_idx)));
        ix.appendChild(document.createTextNode(' vs Def '));ix.appendChild(el('b',null,String(m.def_idx)));
        rtHd.appendChild(ix);
      }
      const eCls=m.edge_team===m.off_team||m.edge_label==='Elite clash'?'up':m.edge_team===m.def_team?'strong':'flat';
      rtHd.appendChild(el('span','pill '+eCls,m.edge_label));
      hd.appendChild(rtHd);
      c.appendChild(hd);
      const bar=el('div','wscheme-bar');
      bar.appendChild(schemeBtn(m.off_scheme,m.off_team+' Off: '+m.off_scheme,'wscheme'));
      if(m.off_form&&m.off_form.tag){
        const isHot=m.off_form.tag==='Hot';
        bar.appendChild(el('span','wform-tag '+(isHot?'hot':'cold'),m.off_team+' Off '+(isHot?'↑ +':'↓ ')+m.off_form.trend_pts+' L3'));
      }
      bar.appendChild(el('span','wscheme-vs','vs'));
      bar.appendChild(schemeBtn(m.def_scheme,m.def_team+' Def: '+m.def_scheme,'wscheme'));
      if(m.def_form&&m.def_form.tag){
        const isHot=m.def_form.tag==='Hot';
        bar.appendChild(el('span','wform-tag '+(isHot?'hot':'cold'),m.def_team+' Def '+(isHot?'↑ +':'↓ ')+m.def_form.trend_pts+' L3'));
      }
      c.appendChild(bar);
      if((m.metric_clashes||[]).length){
        const cg=el('div','wclashes');
        m.metric_clashes.forEach(x=>cg.appendChild(clashTile(x.label,m.off_team,x.off_idx,x.off_delta,x.off_raw,m.def_team,x.def_idx,x.def_delta,x.def_raw,x.kind,x.edge_team,x.edge_label)));
        c.appendChild(cg);
      }
      const mb=buildMatchupBoard(m.off_scheme,m.def_scheme,m.off_team,m.def_team);
      if(mb)c.appendChild(mb);
      c.appendChild(el('p','wstyle-clash',m.clash));
      if(m.track_record){
        const tr=el('div','wtrack');
        tr.appendChild(el('b',null,'2026 style track record: '));
        tr.appendChild(document.createTextNode(m.track_record));
        c.appendChild(tr);
      }
      if(m.watch_for){
        const wf=el('div','wwatchfor');
        wf.appendChild(el('b',null,'What to watch for'));
        wf.appendChild(document.createTextNode(m.watch_for));
        c.appendChild(wf);
      }
      slist.appendChild(c);
    });
    stSec.appendChild(slist);
    if((g.hidden_edges||[]).length){
      const ew=el('div','wedges-wrap');
      ew.appendChild(el('h4',null,'Hidden edges & recent form'));
      ew.appendChild(el('p','note','Same 100-baseline NFL Index for turnovers, last-3 momentum, penalties, and special teams.'));
      const eg=el('div','wedges');
      g.hidden_edges.forEach(x=>eg.appendChild(clashTile(x.label,x.away_team,x.away_idx,x.away_delta,x.away_raw,x.home_team,x.home_idx,x.home_delta,x.home_raw,x.kind,x.edge_team,x.edge_label)));
      ew.appendChild(eg);
      stSec.appendChild(ew);
    }
    box.appendChild(stSec);
  }

  /* 3. Implications of the Outcomes */
  if(g.implications){
    const imp=g.implications,sec=el('section','card blk');
    const hd=el('div','wimp-head');
    const hleft=el('div');
    hleft.appendChild(el('h3',null,'Implications of the outcomes'));
    hleft.appendChild(el('p','note','Toggle each winner to see how playoff, division, #1-seed, and draft odds shift.'));
    hd.appendChild(hleft);
    const seg=el('div','seg');seg.setAttribute('role','group');seg.setAttribute('aria-label','Outcome scenario');
    [['away','If '+g.away.team+' wins'],['home','If '+g.home.team+' wins']].forEach(([k,lbl])=>{
      const bt=el('button',null,lbl);bt.type='button';bt.setAttribute('aria-pressed',branch===k);
      bt.onclick=()=>{branch=k;drawDetail()};seg.appendChild(bt);
    });
    hd.appendChild(seg);
    sec.appendChild(hd);

    const br=imp.branches[branch];
    const grid=el('div','wimp-grid');
    [['away',g.away,br.away],['home',g.home,br.home]].forEach(([sideKey,tm,st])=>{
      const isW=br.winner===tm.team;
      const c=el('div','wimp-box'),h4=el('h4');
      h4.appendChild(dot(tm.team));h4.appendChild(document.createTextNode(tm.team+' '+tm.name));
      h4.appendChild(el('span','pill '+(isW?'up':'dn'),isW?'Wins':'Loses'));
      c.appendChild(h4);
      c.appendChild(metricRow('Playoff odds',st.base.playoff,st.after.playoff,st.delta.playoff));
      c.appendChild(metricRow('Win '+tm.div,st.base.div,st.after.div,st.delta.div));
      const showBye=Math.max(st.base.bye,st.after.bye,imp[sideKey].if_home.after.bye,imp[sideKey].if_away.after.bye)>=1;
      if(showBye)c.appendChild(metricRow('#1 seed (bye)',st.base.bye,st.after.bye,st.delta.bye));
      const showDraft=Math.max(st.base.top5,st.after.top5,imp[sideKey].if_home.after.top5,imp[sideKey].if_away.after.top5)>=5;
      if(showDraft)c.appendChild(metricRow('Top-5 draft pick',st.base.top5,st.after.top5,st.delta.top5));
      grid.appendChild(c);
    });
    sec.appendChild(grid);

    if((br.notes||[]).length){
      const ul=el('ul','wbullets');br.notes.forEach(t=>ul.appendChild(el('li',null,t)));sec.appendChild(ul);
    }
    if((imp.ripples||[]).length){
      const rp=el('div','wripples');rp.appendChild(el('h4',null,'Who else in the conference cares (ripple effects)'));
      imp.ripples.forEach(r=>{
        const row=el('div','wrip'),l=el('span');
        l.appendChild(dot(r.team));l.appendChild(document.createTextNode(' '+r.team+' ('+r.record+') roots for '+r.roots_for));
        row.appendChild(l);
        row.appendChild(el('span','pill '+(r.roots_for===br.winner?'up':'dn'),(r.roots_for===br.winner?'+':'−')+r.swing.toFixed(1)+' pts '+r.metric));
        rp.appendChild(row);
      });
      sec.appendChild(rp);
    }
    box.appendChild(sec);
  }

  /* 4. What Outcomes to Try & Predict */
  const pred=el('section','card blk');
  pred.appendChild(el('h3',null,'Outcomes to try and predict'));
  pred.appendChild(el('p','note','Different stakes hinge on different outcomes. Each card maps this game’s implications to a concrete forecast and opens a ddyno model pre-loaded with this game’s lines.'));
  const plist=el('div','wpreds');
  (g.predict||[]).forEach(p=>{
    const c=el('div','wpred');
    const pt=el('div','wpred-top');
    pt.appendChild(el('span','wpred-cat',p.category));
    pt.appendChild(el('span','wpred-bench',p.benchmark));
    c.appendChild(pt);
    c.appendChild(el('h4',null,p.title));
    c.appendChild(el('p',null,p.why));
    const act=el('div','wpred-act');
    const a=el('a','btn sm',p.model_label+' →');a.href=p.model_url;act.appendChild(a);
    c.appendChild(act);
    plist.appendChild(c);
  });
  pred.appendChild(plist);
  box.appendChild(pred);
}

async function loadWeek(wk){
  const url='/api/watch'+(wk!=null?'?week='+encodeURIComponent(wk):'');
  try{
    const r=await fetch(url);
    if(!r.ok)throw new Error('HTTP '+r.status);
    slate=await r.json();
    $('eyebrow').textContent='NFL · '+slate.season+' Season · Through Week '+slate.through_week;
    $('subcount').textContent='Week '+slate.week+' · '+slate.games.length+' games ranked';
    $('slateHead').textContent='Week '+slate.week+' ranked by interest';
    const sel=$('wkSel');
    if(!sel.options.length){
      (slate.available_weeks||[slate.week]).forEach(w=>{
        const o=document.createElement('option');o.value=w;o.textContent='Week '+w+(w===slate.active_week?' (current)':'');
        sel.appendChild(o);
      });
    }
    sel.value=String(slate.week);
    selId=slate.games.length?slate.games[0].game_id:null;
    branch='home';
    $('wfoot').textContent='Playoff, division, and draft-order implications come from '+slate.n_sims.toLocaleString()+' remaining-season simulations using nflverse schedules (updated '+slate.updated+').';
    drawList();
  }catch(e){
    $('subcount').textContent='Unavailable';
    $('wlist').replaceChildren(el('p','empty','Could not load the slate right now. Refresh to try again.'));
    $('wdetail').replaceChildren();
  }
}
let trackData=null,tWeek='All',tTier='All',tOut='All',tQuery='',tSchemeQ='',tPair=null,tMatView='heatmap',tMatMetric='epa',tSelWeek=null,openGames=new Set();
const TREND_SERIES=[
  {id:'edge_accuracy_pct',label:'Style Edge %',col:'#3fb950',on:true},
  {id:'scheme_hold_pct',label:'Scheme Hold %',col:'#58a6ff',on:true},
  {id:'cue_hit_pct',label:'Cue Hit %',col:'#f2c14e',on:true},
  {id:'delivered_pct',label:'Delivered %',col:'#a371f7',on:false},
  {id:'fav_win_pct',label:'Favorites Won %',col:'#f0883e',on:false},
];
const SHORT_DEF={
  'Blitz-Heavy / Pressure Defense':'Blitz-Heavy',
  'Aggressive Man-Blitz (Boom-or-Bust)':'Man-Blitz',
  'Ball-Hawk Zone / Cover 3':'Cover 3',
  'Cover 2 / Two-High Shell':'Cover 2',
  'Stacked-Box Run Defense':'Stacked Box',
  'Nickel / Light-Box Coverage':'Nickel Cov',
  'Pass-Rush / Front-Four Pressure':'Front-4 Rush',
  "Bend-Don't-Break Zone":'Base Zone',
};

function setView(v,push){
  const isTrack=v==='track';
  $('wt-slate').setAttribute('aria-selected',!isTrack);
  $('wt-track').setAttribute('aria-selected',isTrack);
  $('p-slate').hidden=isTrack;
  $('p-track').hidden=!isTrack;
  $('wkWrap').style.display=isTrack?'none':'';
  if(push){
    const target=isTrack?'/watch/track':'/watch'+(slate&&slate.week!==slate.active_week?'?week='+slate.week:'');
    if(location.pathname+location.search!==target)history.replaceState(null,'',target);
  }
  if(isTrack){
    if(trackData){
      $('subcount').textContent=trackData.games_graded+' games verified · Weeks '+trackData.weeks_evaluated[0]+'–'+trackData.weeks_evaluated[trackData.weeks_evaluated.length-1];
    }else loadTrack();
  }else if(slate){
    $('subcount').textContent='Week '+slate.week+' · '+slate.games.length+' games ranked';
  }
}

function drawTrack(){
  const root=$('trackRoot');
  if(!trackData){root.replaceChildren(el('div','card blk',null));return}
  const S=trackData.summary;
  const wrap=el('div','tstack');

  /* 1. Headline 4-metric scorecard */
  const cards=el('div','tcards');
  const mkCard=(lbl,val,sub)=>{const c=el('div','card tcard');c.appendChild(el('div','tl',lbl));c.appendChild(el('div','tv',val));c.appendChild(el('div','ts',sub));cards.appendChild(c)};
  mkCard('Scheme diagnosis held',S.scheme_hold_pct.toFixed(1)+'%',S.scheme_checks+' pregame offense & defense scheme checks across '+trackData.games_graded+' games');
  mkCard('Style edge accuracy',S.edge_accuracy_pct.toFixed(1)+'%',S.edge_calls+' directional NFL-Index edge calls won the EPA/play battle');
  mkCard('What-to-watch-for hit rate',S.cue_hit_pct.toFixed(1)+'%',S.cue_checks+' observable on-field cues graded strictly against game winners');
  mkCard('Favorites & stakes',S.fav_win_pct.toFixed(1)+'%', 'Favorites won straight-up ('+S.fav_cover_pct.toFixed(1)+'% ATS) · '+S.high_stakes_upset_pct.toFixed(0)+'% upsets in top games');
  wrap.appendChild(cards);

  /* 2. Weekly Accuracy Trend SVG Chart (Week 3 -> latest) */
  const wt=trackData.weekly_trend||[];
  if(wt.length>=2){
    if(tSelWeek==null||!wt.some(w=>w.week===tSelWeek))tSelWeek=wt[wt.length-1].week;
    const trCard=el('section','card blk');
    const th=el('div','tchart-head'),thL=el('div');
    thL.appendChild(el('h3',null,'Week-by-week verification trend'));
    thL.appendChild(el('p','note','Point-in-time accuracy each week (using only prior weeks). Dashed line = 50% coin-flip baseline. Tap any week dot to inspect.'));
    th.appendChild(thL);
    const sBar=el('div','tseries');
    const chartBox=el('div','tchart-box');
    const tip=el('div','tchart-tip');

    const paintChart=()=>{
      chartBox.replaceChildren();
      const W=760,H=208,pL=40,pR=18,pT=14,pB=28,pw=W-pL-pR,ph=H-pT-pB;
      const svg=sv('svg',{viewBox:'0 0 '+W+' '+H,role:'img','aria-label':'Weekly verification accuracy trend chart'});
      const xOf=i=>pL+(wt.length>1?(i/(wt.length-1))*pw:pw/2);
      const yOf=v=>pT+(1-Math.max(0,Math.min(100,v))/100)*ph;

      /* Gridlines & 50% baseline */
      [25,50,75,100].forEach(v=>{
        const y=yOf(v);
        svg.appendChild(sv('line',{x1:pL,y1:y,x2:W-pR,y2:y,stroke:v===50?'rgba(230,237,243,.34)':'rgba(230,237,243,.09)','stroke-width':v===50?'1.3':'1','stroke-dasharray':v===50?'5 4':''}));
        svg.appendChild(sv('text',{x:pL-6,y:y+3,fill:v===50?'rgba(230,237,243,.72)':'rgba(139,148,158,.7)','font-size':'10','font-weight':v===50?'700':'500','text-anchor':'end'},v+'%'));
      });
      svg.appendChild(sv('text',{x:W-pR,y:yOf(50)-4,fill:'rgba(230,237,243,.48)','font-size':'9','font-weight':'600','text-anchor':'end'},'50% baseline'));

      /* Selected week vertical guide */
      const selIdx=wt.findIndex(w=>w.week===tSelWeek);
      if(selIdx>=0){
        const sx=xOf(selIdx);
        svg.appendChild(sv('line',{x1:sx,y1:pT,x2:sx,y2:H-pB,stroke:'rgba(88,166,255,.35)','stroke-width':'1.5'}));
      }

      /* X-axis labels */
      wt.forEach((w,i)=>{
        const x=xOf(i),isSel=w.week===tSelWeek;
        const tx=sv('text',{x,y:H-8,fill:isSel?'#e6edf3':'rgba(139,148,158,.8)','font-size':'10.5','font-weight':isSel?'800':'600','text-anchor':'middle',style:'cursor:pointer'},'Wk '+w.week);
        tx.onclick=()=>{tSelWeek=w.week;paintChart()};
        svg.appendChild(tx);
      });

      /* Active series lines + points */
      TREND_SERIES.filter(s=>s.on).forEach(ser=>{
        const pts=wt.map((w,i)=>[xOf(i),yOf(w[ser.id]||0),w]);
        const d='M'+pts.map(p=>p[0].toFixed(1)+','+p[1].toFixed(1)).join(' L');
        svg.appendChild(sv('path',{d,fill:'none',stroke:ser.col,'stroke-width':'2.4','stroke-linecap':'round','stroke-linejoin':'round'}));
        pts.forEach(([x,y,w])=>{
          const isSel=w.week===tSelWeek;
          const dotEl=sv('circle',{cx:x,cy:y,r:isSel?'5.2':'3.4',fill:ser.col,stroke:'#0d1117','stroke-width':'1.6',style:'cursor:pointer'});
          dotEl.onclick=()=>{tSelWeek=w.week;paintChart()};
          svg.appendChild(dotEl);
        });
      });
      chartBox.appendChild(svg);

      const cw=wt.find(w=>w.week===tSelWeek)||wt[wt.length-1];
      tip.replaceChildren();
      tip.appendChild(el('b',null,'Week '+cw.week+' ('+cw.games+' games)'));
      TREND_SERIES.forEach(ser=>{
        const sp=el('span'),dt=el('i');dt.style.cssText='display:inline-block;width:7px;height:7px;border-radius:50%;margin-right:4px;background:'+ser.col;
        sp.appendChild(dt);sp.appendChild(document.createTextNode(ser.label.replace(' %','')+': '));
        sp.appendChild(el('b',null,(cw[ser.id]||0).toFixed(1)+'%'));
        tip.appendChild(sp);
      });
    };

    TREND_SERIES.forEach(ser=>{
      const b=el('button','tseries-btn');b.type='button';b.setAttribute('aria-pressed',ser.on);
      const ic=el('i');ic.style.background=ser.col;b.appendChild(ic);b.appendChild(document.createTextNode(ser.label));
      b.onclick=()=>{
        const activeCount=TREND_SERIES.filter(x=>x.on).length;
        if(ser.on&&activeCount===1)return;
        ser.on=!ser.on;b.setAttribute('aria-pressed',ser.on);paintChart();
      };
      sBar.appendChild(b);
    });
    th.appendChild(sBar);trCard.appendChild(th);
    trCard.appendChild(chartBox);trCard.appendChild(tip);
    paintChart();
    wrap.appendChild(trCard);
  }

  /* 3. Normalized NFL-Index Metric Edge Verification (Unit Clashes + Game Hidden Edges) */
  const mv=trackData.metric_verification||[];
  if(mv.length){
    const mvCard=el('section','card blk');
    mvCard.appendChild(el('h3',null,'Normalized NFL-Index metric verification'));
    mvCard.appendChild(el('p','note','Walk-forward test of every 100-baseline matchup metric on Why Watch whenever one side holds a pregame edge of +8 or more index points. Vertical tick = 50% coin flip.'));
    const mg=el('div','tmver-grid');
    const mkCol=(title,sub,items,outLbl)=>{
      const col=el('div','tmver-col');
      col.appendChild(el('h4',null,title));
      col.appendChild(el('p','note',sub));
      items.forEach(m=>{
        const r=el('div','tmver-row');
        const tp=el('div','tmver-top');
        tp.appendChild(el('span',null,m.label));
        tp.appendChild(el('small',null,m.calls+' calls (≥+8 edge)'));
        r.appendChild(tp);
        const bars=el('div','tmver-bars');
        const mkLine=(lbl,pct)=>{
          const ln=el('div','tmver-line');
          ln.appendChild(el('span',null,lbl));
          const tr=el('div','tmver-tr'),fill=el('i');
          fill.style.width=Math.max(4,Math.min(100,pct))+'%';
          fill.style.background=pct>=60?'var(--up)':pct>=54?'var(--acc)':'var(--warn)';
          tr.appendChild(fill);ln.appendChild(tr);
          ln.appendChild(el('span','tmver-pct',pct.toFixed(1)+'%'));
          bars.appendChild(ln);
        };
        mkLine('Won stat',m.stat_hit_pct);
        mkLine(outLbl,m.outcome_hit_pct);
        r.appendChild(bars);
        col.appendChild(r);
      });
      return col;
    };
    mg.appendChild(mkCol('Unit matchup edges (Off vs Def)','Did the favored unit win that stat battle & overall EPA/play?',mv.filter(m=>m.scope==='unit'),'Won EPA'));
    mg.appendChild(mkCol('Hidden edges (Away vs Home)','Did the favored team win that stat battle & win the game?',mv.filter(m=>m.scope==='game'),'Won game'));
    mvCard.appendChild(mg);
    wrap.appendChild(mvCard);
  }

  /* 4. Watch Tier Calibration + What-to-Watch-For Cues (2-col on desktop) */
  const g2=el('div','tgrid2');

  const tierCard=el('section','card blk');
  tierCard.appendChild(el('h3',null,'How watch tiers actually played out'));
  tierCard.appendChild(el('p','note','Walk-forward point-in-time test (Weeks '+trackData.weeks_evaluated[0]+'–'+trackData.weeks_evaluated[trackData.weeks_evaluated.length-1]+', using only prior weeks). A game “delivered” if it finished within 8 pts/OT, hit 50+ pts within 14, or saw a 5+ pt underdog win.'));
  const tw=el('div','tw'),tbl=el('table'),hr=el('tr');
  ['Tier','Games','Delivered','1-Score','Avg Margin','Avg Total','Upsets'].forEach(h=>hr.appendChild(el('th',null,h)));
  tbl.appendChild(hr);
  (trackData.tiers||[]).forEach(r=>{
    const tr=el('tr');
    const td0=el('td');td0.appendChild(el('span','pill '+tierCls(r.tier),r.tier));tr.appendChild(td0);
    [String(r.games),r.delivered_pct.toFixed(0)+'%',r.one_score_pct.toFixed(0)+'%',r.avg_margin.toFixed(1),r.avg_total.toFixed(1),r.upset_pct.toFixed(0)+'%'].forEach(v=>tr.appendChild(el('td',null,v)));
    tbl.appendChild(tr);
  });
  tw.appendChild(tbl);tierCard.appendChild(tw);
  g2.appendChild(tierCard);

  const cueCard=el('section','card blk');
  cueCard.appendChild(el('h3',null,'“What to watch for” cue accuracy'));
  const cn=el('p','note','Each matchup’s live viewing cue is tested strictly against winning the game—no EPA circularity. Shows overall hit rate and win rate when the offense hit its cue.');
  cn.style.marginBottom='10px';cueCard.appendChild(cn);
  (trackData.cues||[]).filter(c=>c.games>=3).forEach(c=>{
    const row=el('div','tcue-bar');
    const nm=el('div',null,c.cue_type);nm.appendChild(el('small',null,c.games+' checks · offense won '+c.when_triggered_pct.toFixed(0)+'% when cue hit'));row.appendChild(nm);
    const tr=el('div','tr'),i=el('i');i.style.width=Math.max(4,c.hit_pct)+'%';if(c.hit_pct>=65)i.style.background='var(--up)';else if(c.hit_pct<55)i.style.background='var(--warn)';tr.appendChild(i);row.appendChild(tr);
    row.appendChild(el('span','pill '+(c.hit_pct>=65?'up':c.hit_pct>=55?'strong':'flat'),c.hit_pct.toFixed(0)+'%'));
    cueCard.appendChild(row);
  });
  g2.appendChild(cueCard);
  wrap.appendChild(g2);

  /* 5. Interactive Scheme-vs-Scheme Heatmap Matrix + Table Toggle */
  const matCard=el('section','card blk');
  const mh=el('div','hmap-head'),mhL=el('div');
  mhL.appendChild(el('h3',null,'Which schemes beat which in '+trackData.season));
  mhL.appendChild(el('p','note','Green = offense dominated, red = defense dominated. Click any cell to filter the game log below to that exact scheme pairing, or click any scheme name for its playbook.'));
  mh.appendChild(mhL);
  const mhCtrls=el('div','ttools');mhCtrls.style.margin='0';
  const vSeg=el('div','seg');vSeg.setAttribute('role','group');vSeg.setAttribute('aria-label','Matrix view');
  [['heatmap','Heatmap'],['table','Table']].forEach(([k,lbl])=>{
    const b=el('button',null,lbl);b.type='button';b.setAttribute('aria-pressed',tMatView===k);
    b.onclick=()=>{tMatView=k;paintMatrix();[...vSeg.children].forEach((c,i)=>c.setAttribute('aria-pressed',(i===0?'heatmap':'table')===tMatView))};
    vSeg.appendChild(b);
  });
  const mSeg=el('div','seg');mSeg.setAttribute('role','group');mSeg.setAttribute('aria-label','Heatmap metric');
  [['epa','EPA/play'],['win','Off Win %']].forEach(([k,lbl])=>{
    const b=el('button',null,lbl);b.type='button';b.setAttribute('aria-pressed',tMatMetric===k);
    b.onclick=()=>{tMatMetric=k;paintMatrix();[...mSeg.children].forEach((c,i)=>c.setAttribute('aria-pressed',(i===0?'epa':'win')===tMatMetric))};
    mSeg.appendChild(b);
  });
  mhCtrls.appendChild(vSeg);mhCtrls.appendChild(mSeg);mh.appendChild(mhCtrls);
  matCard.appendChild(mh);

  const mtTools=el('div','ttools');
  const sq=el('input','search');sq.type='search';sq.placeholder='Filter by scheme (e.g. Blitz, Cover 2, Spread)';sq.value=tSchemeQ;
  mtTools.appendChild(sq);matCard.appendChild(mtTools);
  const matBody=el('div');matCard.appendChild(matBody);

  let logCardEl=null,paintLogFn=null;
  const paintMatrix=()=>{
    mtTools.style.display=tMatView==='table'?'':'none';
    mSeg.style.display=tMatView==='heatmap'?'':'none';
    matBody.replaceChildren();
    if(tMatView==='heatmap'&&trackData.heatmap&&(trackData.heatmap.off_schemes||[]).length){
      const hm=trackData.heatmap;
      const byKey=new Map();
      (hm.cells||[]).forEach(c=>byKey.set(c.off_scheme+'|'+c.def_scheme,c));
      const wrapH=el('div','hmap-wrap'),t=el('table','hmap');
      const hr=el('tr');
      hr.appendChild(el('th',null,'Offense / Defense'));
      hm.def_schemes.forEach(ds=>{
        const th=el('th');
        const b=schemeBtn(ds,SHORT_DEF[ds]||ds,'scheme-link');b.title=ds+' — click for playbook';
        th.appendChild(b);hr.appendChild(th);
      });
      t.appendChild(hr);
      hm.off_schemes.forEach(os=>{
        const tr=el('tr');
        const td0=el('td');td0.appendChild(schemeBtn(os,os,'scheme-link'));tr.appendChild(td0);
        hm.def_schemes.forEach(ds=>{
          const td=el('td');
          const cell=byKey.get(os+'|'+ds);
          if(!cell){td.appendChild(el('span','hmap-empty','—'));tr.appendChild(td);return}
          const btn=el('button','hmap-btn');btn.type='button';
          const isEpa=tMatMetric==='epa';
          const val=isEpa?((cell.avg_epa>0?'+':'')+cell.avg_epa.toFixed(2)):(cell.off_win_pct.toFixed(0)+'%');
          const strength=isEpa?Math.max(-1,Math.min(1,cell.avg_epa/0.22)):Math.max(-1,Math.min(1,(cell.off_win_pct-50)/40));
          const alpha=(0.1+0.34*Math.abs(strength)).toFixed(2);
          btn.style.background=strength>=0.12?'rgba(46,204,113,'+alpha+')':strength<=-0.12?'rgba(255,107,107,'+alpha+')':'rgba(139,148,158,.12)';
          btn.title=os+' vs '+ds+' ('+cell.games+'g): '+(cell.avg_epa>0?'+':'')+cell.avg_epa.toFixed(2)+' EPA/pl · '+cell.off_win_pct.toFixed(0)+'% Off win · '+cell.avg_pts.toFixed(1)+' PPG. Click to view games.';
          btn.appendChild(el('b',null,val));
          btn.appendChild(el('span',null,cell.games+'g'));
          btn.onclick=()=>{
            tPair={off:os,def:ds};
            if(paintLogFn)paintLogFn();
            if(logCardEl)logCardEl.scrollIntoView({behavior:'smooth',block:'start'});
          };
          td.appendChild(btn);tr.appendChild(td);
        });
        t.appendChild(tr);
      });
      wrapH.appendChild(t);matBody.appendChild(wrapH);
      return;
    }
    const q=tSchemeQ.trim().toLowerCase();
    const rows=(trackData.scheme_matrix||[]).filter(r=>!q||(r.off_scheme+' '+r.def_scheme).toLowerCase().includes(q));
    if(!rows.length){matBody.appendChild(el('p','note','No scheme pairings match that filter.'));return}
    const twm=el('div','tw'),t=el('table','mat-tbl'),h=el('tr');
    ['Offensive scheme','Defensive scheme','Games','Off Win %','+EPA %','Avg EPA/play','Off PPG'].forEach(x=>h.appendChild(el('th',null,x)));
    t.appendChild(h);
    rows.forEach(r=>{
      const tr=el('tr');
      const td1=el('td');td1.appendChild(schemeBtn(r.off_scheme,r.off_scheme,'scheme-link'));tr.appendChild(td1);
      const td2=el('td');td2.appendChild(schemeBtn(r.def_scheme,r.def_scheme,'scheme-link'));tr.appendChild(td2);
      tr.appendChild(el('td',null,String(r.games)));
      tr.appendChild(el('td',null,r.off_win_pct.toFixed(0)+'%'));
      tr.appendChild(el('td',null,r.off_pos_epa_pct.toFixed(0)+'%'));
      const eTd=el('td');eTd.appendChild(el('span','pill '+(r.avg_epa>=0.04?'up':r.avg_epa<=-0.04?'dn':'flat'),(r.avg_epa>0?'+':'')+r.avg_epa.toFixed(2)));tr.appendChild(eTd);
      tr.appendChild(el('td',null,r.avg_pts.toFixed(1)));
      t.appendChild(tr);
    });
    twm.appendChild(t);matBody.appendChild(twm);
  };
  sq.oninput=()=>{tSchemeQ=sq.value;paintMatrix()};
  paintMatrix();
  wrap.appendChild(matCard);

  /* 6. Verifiable Game-by-Game Audit Log */
  const logCard=el('section','card blk');
  logCardEl=logCard;
  logCard.appendChild(el('h3',null,'Game-by-game verification log'));
  logCard.appendChild(el('p','note','Click any completed game to inspect what Why Watch diagnosed pregame (including NFL Index unit ratings) versus how the schemes, stakes, and “what to watch for” cues actually played out.'));
  const lTools=el('div','ttools');
  const gq=el('input','search');gq.type='search';gq.placeholder='Search team or scheme';gq.value=tQuery;
  const wkSel=el('select','wsel');wkSel.setAttribute('aria-label','Filter by week');
  const oAllW=document.createElement('option');oAllW.value='All';oAllW.textContent='All weeks';wkSel.appendChild(oAllW);
  [...(trackData.weeks_evaluated||[])].reverse().forEach(w=>{const o=document.createElement('option');o.value=String(w);o.textContent='Week '+w;wkSel.appendChild(o)});
  wkSel.value=tWeek;
  const trSel=el('select','wsel');trSel.setAttribute('aria-label','Filter by tier');
  ['All','Must Watch','Strong Watch','Intriguing','Niche'].forEach(t=>{const o=document.createElement('option');o.value=t;o.textContent=t==='All'?'All tiers':t;trSel.appendChild(o)});
  trSel.value=tTier;
  const outSel=el('select','wsel');outSel.setAttribute('aria-label','Filter by outcome');
  [['All','All outcomes'],['delivered','Delivered ✓'],['upset','Upsets'],['edge_hit','Edge hits ✓'],['edge_miss','Edge misses ✕']].forEach(([v,lbl])=>{
    const o=document.createElement('option');o.value=v;o.textContent=lbl;outSel.appendChild(o);
  });
  outSel.value=tOut;
  const pairSlot=el('span');
  const cnt=el('span','note');
  lTools.appendChild(gq);lTools.appendChild(wkSel);lTools.appendChild(trSel);lTools.appendChild(outSel);lTools.appendChild(pairSlot);lTools.appendChild(cnt);
  logCard.appendChild(lTools);
  const gList=el('div');logCard.appendChild(gList);

  const paintLog=()=>{
    pairSlot.replaceChildren();
    if(tPair){
      const ch=el('button','tfilter-chip',tPair.off+' vs '+(SHORT_DEF[tPair.def]||tPair.def)+' ✕');ch.type='button';
      ch.onclick=()=>{tPair=null;paintLog()};
      pairSlot.appendChild(ch);
    }
    const q=tQuery.trim().toLowerCase();
    const gs=(trackData.games||[]).filter(g=>{
      if(tWeek!=='All'&&String(g.week)!==tWeek)return false;
      if(tTier!=='All'&&g.tier!==tTier)return false;
      if(tOut==='delivered'&&!g.delivered)return false;
      if(tOut==='upset'&&!g.upset)return false;
      if(tOut==='edge_hit'&&!(g.sides||[]).some(s=>s.edge_hit===true))return false;
      if(tOut==='edge_miss'&&!(g.sides||[]).some(s=>s.edge_hit===false))return false;
      if(tPair&&!(g.sides||[]).some(s=>s.off_scheme===tPair.off&&s.def_scheme===tPair.def))return false;
      if(!q)return true;
      const hay=[g.away_team,g.home_team,g.tier,g.stakes_pre,g.stakes_outcome,...(g.sides||[]).map(s=>s.off_scheme+' '+s.def_scheme+' '+s.cue.cue_type)].join(' ').toLowerCase();
      return hay.includes(q);
    });
    cnt.textContent=gs.length+(gs.length===1?' game':' games');
    gList.replaceChildren();
    if(!gs.length){gList.appendChild(el('p','empty','No graded games match those filters.'));return}
    gs.forEach(g=>{
      const row=el('div','tgame');
      const isOpen=openGames.has(g.game_id)||!!tPair;
      const hd=el('button','tgame-hd');hd.type='button';hd.setAttribute('aria-expanded',isOpen);
      hd.appendChild(el('span','tgame-wk','Wk '+g.week));
      const mn=el('div','tgame-main');
      const tp=el('div','tgame-top');
      tp.appendChild(dot(g.away_team));tp.appendChild(document.createTextNode(g.away_team+' '+g.away_score+' – '+g.home_score+' '+g.home_team));tp.appendChild(dot(g.home_team));
      if(g.overtime)tp.appendChild(el('span','wtag','OT'));
      mn.appendChild(tp);
      const schHits=(g.sides||[]).reduce((a,s)=>a+(s.off_held?1:0)+(s.def_held?1:0),0);
      const cueHits=(g.sides||[]).reduce((a,s)=>a+(s.cue.correct?1:0),0);
      const subBits=['Pregame '+g.spread_label,'Score '+g.interest_score+'/100'];
      if((g.sides||[]).length){subBits.push('Schemes '+schHits+'/4');subBits.push('Cues '+cueHits+'/2')}
      mn.appendChild(el('div','tgame-sub',subBits.join(' · ')));
      hd.appendChild(mn);
      const rt=el('div','tgame-rt');
      rt.appendChild(el('span','pill '+tierCls(g.tier),g.tier));
      rt.appendChild(el('span','pill '+(g.delivered?'up':'flat'),g.delivered?'Delivered ✓':'Lopsided'));
      hd.appendChild(rt);

      const body=el('div','tgame-body');body.hidden=!isOpen;
      const st=el('div','tgame-stakes');
      st.appendChild(el('b',null,'Stakes'));
      st.appendChild(document.createTextNode(g.stakes_pre+' → '+g.stakes_outcome));
      body.appendChild(st);

      if((g.sides||[]).length){
        const sdGrid=el('div','tsides');
        g.sides.forEach(s=>{
          const box=el('div','tside');
          const sh=el('div','tside-h');
          const shL=el('span');shL.appendChild(dot(s.off_team));shL.appendChild(document.createTextNode(' When '+s.off_team+' had the ball'));
          if(s.off_idx!=null&&s.def_idx!=null)shL.appendChild(el('span','wstyle-idx',' · Off '+s.off_idx+' vs Def '+s.def_idx));
          sh.appendChild(shL);
          const eTxt=s.edge_hit===true?s.pred_edge+' ✓':s.edge_hit===false?s.pred_edge+' ✕':s.pred_edge;
          sh.appendChild(el('span','pill '+(s.edge_hit===true?'up':s.edge_hit===false?'dn':'flat'),eTxt));
          box.appendChild(sh);

          const r1=el('div','tside-row');
          const r1L=el('div');r1L.appendChild(document.createTextNode(s.off_team+' Off: '));r1L.appendChild(schemeBtn(s.off_scheme,s.off_scheme,'scheme-link'));r1.appendChild(r1L);
          r1.appendChild(el('span',null,'Actual: '+s.off_actual));
          r1.appendChild(el('span','pill '+(s.off_held?'up':'flat'),s.off_held?'Held ✓':'Shifted'));
          box.appendChild(r1);

          const r2=el('div','tside-row');
          const r2L=el('div');r2L.appendChild(document.createTextNode(s.def_team+' Def: '));r2L.appendChild(schemeBtn(s.def_scheme,s.def_scheme,'scheme-link'));r2.appendChild(r2L);
          r2.appendChild(el('span',null,'Actual: '+s.def_actual));
          r2.appendChild(el('span','pill '+(s.def_held?'up':'flat'),s.def_held?'Held ✓':'Shifted'));
          box.appendChild(r2);

          const r3=el('div','tside-row');
          const cL=el('div',null,'Cue ('+s.cue.cue_type+'): '+s.cue.rule);
          cL.appendChild(el('span',null,' · Actual: '+s.cue.actual+' (Off EPA '+(s.actual_epa>0?'+':'')+s.actual_epa.toFixed(2)+')'));
          r3.appendChild(cL);
          r3.appendChild(el('span','pill '+(s.cue.correct?'up':'dn'),s.cue.correct?s.cue.verdict+' ✓':s.cue.verdict+' ✕'));
          box.appendChild(r3);
          sdGrid.appendChild(box);
        });
        body.appendChild(sdGrid);
      }

      hd.onclick=()=>{
        if(openGames.has(g.game_id))openGames.delete(g.game_id);else openGames.add(g.game_id);
        const nowOpen=openGames.has(g.game_id);
        hd.setAttribute('aria-expanded',nowOpen);body.hidden=!nowOpen;
      };
      row.appendChild(hd);row.appendChild(body);gList.appendChild(row);
    });
  };
  paintLogFn=paintLog;
  gq.oninput=()=>{tQuery=gq.value;paintLog()};
  wkSel.onchange=()=>{tWeek=wkSel.value;paintLog()};
  trSel.onchange=()=>{tTier=trSel.value;paintLog()};
  outSel.onchange=()=>{tOut=outSel.value;paintLog()};
  paintLog();
  wrap.appendChild(logCard);

  root.replaceChildren(wrap);
}

async function loadTrack(){
  try{
    const r=await fetch('/api/watch/track');
    if(!r.ok)throw new Error('HTTP '+r.status);
    trackData=await r.json();
    if(!$('p-track').hidden){
      $('eyebrow').textContent='NFL · '+trackData.season+' Season · Walk-Forward Verification';
      $('subcount').textContent=trackData.games_graded+' games verified · Weeks '+trackData.weeks_evaluated[0]+'–'+trackData.weeks_evaluated[trackData.weeks_evaluated.length-1];
    }
    drawTrack();
  }catch(e){
    $('trackRoot').replaceChildren(el('div','card blk',null));
    $('trackRoot').firstChild.appendChild(el('p','empty','Could not load verification track record right now. Refresh to try again.'));
  }
}

$('wt-slate').onclick=()=>setView('slate',true);
$('wt-track').onclick=()=>setView('track',true);
$('wq').addEventListener('input',drawList);
$('wkSel').addEventListener('change',e=>loadWeek(e.target.value));
const startTrack=location.pathname==='/watch/track'||location.hash==='#track';
loadWeek(new URLSearchParams(location.search).get('week'));
if(startTrack)setView('track',false);else loadTrack();
</script></body></html>"""

HUB = HUB.replace("__FIGJS__", FIGJS)
MODEL = MODEL.replace("__FIGJS__", FIGJS)
WATCH = WATCH.replace("__FIGJS__", FIGJS).replace("__SCHEMES__", json.dumps(schemes.SCHEMES))

