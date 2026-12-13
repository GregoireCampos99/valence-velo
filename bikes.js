const Bikes=(()=>{
  const base='https://valence.publicbikesystem.net/customer/gbfs/v2/en/'
  let info,expires=0
  function merge(metadata,status,inside){
    const lookup=new Map(status.data.stations.map(s=>[s.station_id,s]))
    const rows=[]
    for(const station of metadata.data.stations){
      const pt=[station.lat,station.lon]
      if(!inside(pt))continue
      const s=lookup.get(station.station_id)
      const valid=s?.is_installed && Live.recent(s.last_reported)
      const bikes=valid && s.is_renting && Number.isInteger(s.num_bikes_available)?s.num_bikes_available:null
      const docks=valid && s.is_returning && Number.isInteger(s.num_docks_available)?s.num_docks_available:null
      rows.push({pt,id:station.station_id,name:station.name,bikes,docks,time:s?.last_reported})
    }
    const available=rows.filter(r=>r.bikes!==null)
    return {time:status.last_updated,ttl:status.ttl,rows,
      count:available.length?available.reduce((sum,r)=>sum+r.bikes,0):null}
  }
  async function load(){
    const inside=await Live.city()
    if(!info || Live.now()>=expires){
      info=await Live.request(base+'station_information')
      expires=Live.now()+Math.max(3600,Number(info.ttl)||0)
    }
    return merge(info,await Live.request(base+'station_status'),inside)
  }
  function color(r){
    return r.bikes===null?'#697888':r.bikes===0?'#bd2545':r.bikes<=2?'#c56208':'#00775e'
  }
  function alternatives(row,rows,distance){
    const need=row.docks===0 && row.bikes!==0?'docks':'bikes'
    return rows.filter(r=>r.id!==row.id && r[need]>0)
      .map(r=>({r,metres:Math.round(distance(row.pt,r.pt))}))
      .sort((a,b)=>a.metres-b.metres).slice(0,2)
  }
  return {load,merge,color,alternatives}
})()
