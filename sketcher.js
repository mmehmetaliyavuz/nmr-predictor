() => {
  const ns='http://www.w3.org/2000/svg';
  let atoms=[], bonds=[], selected=-1, history=[];
  const get=()=>document.querySelector('#nmr-sketcher');
  function snap(){history.push(JSON.stringify([atoms,bonds,selected])); if(history.length>100)history.shift();}
  function el(name, attrs){const e=document.createElementNS(ns,name);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,v);return e;}
  function draw(){
    const root=get(); if(!root)return;
    const svg=root.querySelector('#sk-canvas'); svg.replaceChildren();
    for(const b of bonds){
      const a=atoms[b.a], c=atoms[b.b], dx=c.x-a.x,dy=c.y-a.y,d=Math.hypot(dx,dy)||1;
      for(let j=0;j<b.order;j++){let f=(j-(b.order-1)/2)*5; svg.append(el('line',{x1:a.x-dy/d*f,y1:a.y+dx/d*f,x2:c.x-dy/d*f,y2:c.y+dx/d*f,stroke:'#263c50','stroke-width':2.7}));}
    }
    atoms.forEach((a,i)=>{
      const g=el('g',{'data-atom':i});
      g.append(el('circle',{cx:a.x,cy:a.y,r:18,fill:selected===i?'#d6f5ed':'#ffffff',stroke:selected===i?'#0f766e':'#cbd5e1','stroke-width':selected===i?2.5:1.2}));
      const t=el('text',{x:a.x,y:a.y+5,'text-anchor':'middle','font-size':14,'font-weight':700,fill:{O:'#b91c1c',N:'#1d4ed8',F:'#15803d',Cl:'#15803d',Br:'#92400e'}[a.symbol]||'#18334a'});t.textContent=a.symbol;g.append(t);
      svg.append(g);
    });
    root.querySelector('#sk-message').textContent=atoms.length ? atoms.length+' atom · '+bonds.length+' bağ'+(selected>=0?' · Seçili atom: '+(selected+1):' · Atom seçilmedi') : 'Boş alana tıklayarak atom ekleyin. Seçili atomdan yeni atom veya bağ oluşturabilirsiniz.';
  }
  function addBond(a,b,order){if(a===b)return; const old=bonds.find(x=>(x.a===a&&x.b===b)||(x.a===b&&x.b===a));if(old)old.order=order;else bonds.push({a,b,order});}
  function init(){
    const root=get(); if(!root||root.dataset.ready)return; root.dataset.ready='1';
    const svg=root.querySelector('#sk-canvas'); draw();
    svg.addEventListener('click',e=>{
      const g=e.target.closest('[data-atom]');
      const order=Number(root.querySelector('#sk-order').value);
      if(g){const i=Number(g.dataset.atom);if(selected===i)selected=-1;else if(selected>=0){snap();addBond(selected,i,order);selected=i;}else selected=i;}
      else{if(atoms.length>=100)return;const pt=svg.createSVGPoint();pt.x=e.clientX;pt.y=e.clientY;const p=pt.matrixTransform(svg.getScreenCTM().inverse());snap();const i=atoms.length;atoms.push({x:p.x,y:p.y,symbol:root.querySelector('#sk-element').value});if(selected>=0)addBond(selected,i,order);selected=i;}
      draw();
    });
    root.querySelectorAll('[data-tool]').forEach(btn=>btn.addEventListener('click',()=>{
      const t=btn.dataset.tool;
      if(t==='undo'){if(history.length)[atoms,bonds,selected]=JSON.parse(history.pop());}
      if(t==='clear'){snap();atoms=[];bonds=[];selected=-1;}
      if(t==='delete'&&selected>=0){snap();const i=selected;atoms.splice(i,1);bonds=bonds.filter(b=>b.a!==i&&b.b!==i).map(b=>({a:b.a-(b.a>i),b:b.b-(b.b>i),order:b.order}));selected=-1;}
      draw();
    }));
  }
  const pad=(v,n)=>String(v).padStart(n,' ');
  window.nmrGetMolBlock=()=>{
    if(!atoms.length)return '';
    const lines=['NMR Lab sketch','  NMRLAB          2D','',pad(atoms.length,3)+pad(bonds.length,3)+'  0  0  0  0            999 V2000'];
    for(const a of atoms)lines.push(pad((a.x/45).toFixed(4),10)+pad((-a.y/45).toFixed(4),10)+pad('0.0000',10)+' '+a.symbol.padEnd(3,' ')+' 0  0  0  0  0  0  0  0  0  0  0  0');
    for(const b of bonds)lines.push(pad(b.a+1,3)+pad(b.b+1,3)+pad(b.order,3)+'  0  0  0  0');
    return lines.concat('M  END','').join('\n');
  };
  init(); new MutationObserver(init).observe(document.body,{childList:true,subtree:true});
}
