// Greedy selection by connectivity gain per metre, within a length budget.
function scenario(network, budget) {
  const parent=network.lengths.map((_,i)=>i)
  const lengths=[...network.lengths]
  function root(i){
    while(parent[i]!==i)i=parent[i]
    return i
  }
  const selected=new Set()
  let used=0
  for(const [index, link] of network.links.entries()){
    const [a,b]=link.pair.map(root)
    if(a===b || used+link.metres>budget+1e-6)continue
    parent[b]=a
    lengths[a]+=lengths[b]+link.metres
    selected.add(index)
    used+=link.metres
  }
  return {selected, used, largest:Math.max(...lengths), count:lengths.length-selected.size}
}

function drawNetwork(network,data){
  const plan=scenario(network,Number(el('budget').value))
  const list=el('ranking')
  list.replaceChildren()
  el('result').innerHTML='<strong>'+network.lengths.length+' → '+plan.count+'</strong>groupes de voies connectées<small>Plus grand groupe : '+(network.lengths[0]/1000).toFixed(1)+' → '+(plan.largest/1000).toFixed(1)+' km</small>'
  el('summary').textContent=plan.selected.size+' liaisons simulées · '+plan.used.toFixed(1)+' m sur '+el('budget').value+' m'
  data.forEach(([kind,name,length,coords],i)=>{
    if(kind==='review')return
    const group=network.groups[i]
    L.polyline(coords,{weight:3,color:group===0?'#007c6c':group===1?'#4753be':'#839598'})
      .bindTooltip(tip('Groupe '+(group+1)+' · '+(network.lengths[group]/1000).toFixed(2)+' km')).addTo(layer)
  })
  network.links.forEach((link,i)=>{
    const chosen=plan.selected.has(i)
    const color=chosen?'#bf420d':'#87529f'
    const line=L.polyline(link.path,{weight:chosen?8:5,color,opacity:.95}).addTo(layer)
    const label=(i+1)+'. '+link.name
    line.bindTooltip(tip(label+' · '+link.metres+' m'))
    const row=document.createElement('button')
    row.style.setProperty('--accent', color)
    row.textContent=label
    if(chosen){row.className='selected';line.bringToFront()}
    const detail=document.createElement('small')
    detail.textContent=(chosen?'Retenue · ':'')+link.metres+' m · groupes '+link.pair.map(v=>v+1).join(' + ')+
      ' · '+link.score.toFixed(1)+' m reliés/m'
    row.append(detail)
    row.onclick=()=>{map.fitBounds(line.getBounds(),{padding:[45,45],maxZoom:17});line.openTooltip()}
    list.append(row)
  })
}
if(typeof module!=='undefined')module.exports={scenario}
