/**
 * NBA Scoring Composition — hand-authored Dash React component, not Plotly.
 *
 * This file is served by Dash's registered custom component package. It uses
 * Dash's already-loaded window.React to create SVG marks, so teammates don't
 * need an npm install, JavaScript build chain, or separate React server.
 *
 * Contract: props.data=[{team,two_pt,three_pt,ft,points,games}],
 *           props.selectedTeam="ALL" | <team>,
 *           props.clickedTeam set via props.setProps({clickedTeam:team}).
 */
(function () {
  'use strict';
  var namespace = (window.nba_custom = window.nba_custom || {});
  var TWO = '#79b9dc';
  var THREE = '#ea923b';
  var FT = '#e5bb54';

  function formatPct(n) { return Number(n).toFixed(1) + '%'; }

  function tiles100(item) {
    var raw = [Math.max(0, +item.two_pt || 0), Math.max(0, +item.three_pt || 0), Math.max(0, +item.ft || 0)];
    var total = raw.reduce(function(a,b){return a+b;},0);
    if (!total) return [];
    var scaled = raw.map(function(n){return 100*n/total;});
    var base = scaled.map(Math.floor);
    var missing = 100 - base.reduce(function(a,b){return a+b;},0);
    var byRemainder = [0,1,2].sort(function(a,b){ return (scaled[b]-base[b])-(scaled[a]-base[a]); });
    for (var k=0; k<missing; k++) base[byRemainder[k%3]]++;
    var out=[];
    [TWO,THREE,FT].forEach(function(color,j){
      for(var i=0;i<base[j];i++)out.push(color);
    });
    return out;
  }

  function ScoringComposition(props) {
    var React = window.React;
    if (!React) return null;
    var h = React.createElement;
    var rows = (Array.isArray(props.data) ? props.data : []).filter(function(d) {
      return d && typeof d.team === 'string' &&
        Number.isFinite(+d.two_pt) && Number.isFinite(+d.three_pt) && Number.isFinite(+d.ft);
    });
    var selectedTeam = props.selectedTeam || 'ALL';
    var lead = rows[0];
    var detail = rows.find(function(d){return d.team === selectedTeam;}) || lead;
    var rowHeight=25, labelX=2, startX=230, scale=4.15, right=startX+100*scale;
    var svgHeight=rows.length*rowHeight+42;

    function chooseTeam(name) {
      if (typeof props.setProps === 'function') {
        props.setProps({clickedTeam: name === selectedTeam ? 'ALL' : name});
      }
    }

    var marks = [];
    // Vertical guides and percentage labels are original SVG marks (not Plotly).
    [0,25,50,75,100].forEach(function(p){
      var x=startX+p*scale;
      marks.push(h('line',{key:'guide-'+p,x1:x,y1:15,x2:x,y2:svgHeight-28,
        stroke:'#e8eef5',strokeWidth:1}));
      marks.push(h('text',{key:'tick-'+p,x:x,y:svgHeight-7,
        fontSize:'11',textAnchor:'middle',fill:'#718096'},p+'%'));
    });
    rows.forEach(function(row,i) {
      var y=16+i*rowHeight;
      var active = row.team===selectedTeam;
      var widths=[+row.two_pt,+row.three_pt,+row.ft];
      var cursor=0, segments=[];
      [TWO,THREE,FT].forEach(function(color,j){
        var w=widths[j]*scale;
        segments.push(h('rect',{key:'s-'+i+'-'+j,x:startX+cursor,y:y,width:Math.max(w,0),height:19,
          fill:color,opacity:selectedTeam==='ALL'||active?1:0.50}));
        if(widths[j]>=12)segments.push(h('text',{key:'pct-'+i+'-'+j,
          x:startX+cursor+w/2,y:y+13,textAnchor:'middle',fontSize:'10',
          fontWeight:'600',fill:'#203044',pointerEvents:'none'},formatPct(widths[j])));
        cursor+=w;
      });
      marks.push(h('g',{key:'row-'+row.team,role:'button',tabIndex:0,
        'aria-label':row.team+' scoring breakdown. Click to select team.',
        onClick:function(){chooseTeam(row.team);},
        onKeyDown:function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();chooseTeam(row.team);}},
        style:{cursor:'pointer',outlineOffset:'2px'}},[
        h('title',{key:'tooltip'},row.team+': 2PT '+formatPct(row.two_pt)+
          ', 3PT '+formatPct(row.three_pt)+', FT '+formatPct(row.ft)),
        h('text',{key:'label',x:labelX,y:y+14,fontSize:12,
          fill:active?'#b45c11':'#253349',fontWeight:active?'700':'400'},row.team),
        active ? h('rect',{key:'selection',x:startX-3,y:y-2,width:right-startX+6,height:23,
          rx:3,fill:'none',stroke:'#cf6520',strokeWidth:2}) : null,
        segments,
        h('rect',{key:'hit',x:startX,y:y,width:Math.max(100*scale,0),height:19,fill:'transparent'})
      ]));
    });

    var squares = detail? tiles100(detail):[];
    var tiles = squares.map(function(color,i){
      return h('rect',{key:i,x:6+(i%10)*21,y:4+Math.floor(i/10)*21,
        width:18,height:18,rx:3,fill:color});
    });
    var summary = detail ? [
      {k:'2PT',v:detail.two_pt,c:TWO},
      {k:'3PT',v:detail.three_pt,c:THREE},
      {k:'FT',v:detail.ft,c:FT}
    ] : [];
    return h('div',{id:props.id,className:'scoring-custom '+(props.className||''),style:props.style || {}},[
      h('div',{key:'intro',className:'scoring-custom-intro'},[
        h('span',{key:'label'},'Click any team to filter the other charts.'),
        h('button',{key:'clear',type:'button',disabled:selectedTeam==='ALL',
          onClick:function(){chooseTeam('ALL');},className:'small-button'},'Show all teams')
      ]),
      rows.length ? h('svg',{key:'bars',viewBox:'0 0 670 '+svgHeight,
        className:'scoring-bar-svg',role:'img',
        'aria-label':'Interactive 100 percent stacked bars of two-point, three-point, and free-throw shares for NBA teams'},marks)
      : h('div',{key:'empty',className:'empty-chart'},'No scoring data available.'),
      h('div',{key:'key',className:'scoring-legend'},[
        h('span',{key:'two'},[h('i',{style:{background:TWO},key:'c'}),' 2-point points']),
        h('span',{key:'three'},[h('i',{style:{background:THREE},key:'c'}),' 3-point points']),
        h('span',{key:'ft'},[h('i',{style:{background:FT},key:'c'}),' Free throws'])
      ]),
      detail ? h('div',{key:'fingerprint',className:'scoring-fingerprint'},[
        h('div',{key:'heading',className:'fingerprint-title'},[
          h('strong',{key:'title'},detail.team+' | scoring fingerprint'),
          h('span',{key:'sub'},'100 tiles = 100% of points scored across '+ detail.games+' games')
        ]),
        h('div',{key:'body',className:'fingerprint-body'},[
          h('svg',{key:'waffle',viewBox:'0 0 220 220',width:'210',height:'210',
            role:'img','aria-label':detail.team+' 100-tile scoring mix'},tiles),
          h('div',{key:'details',className:'fingerprint-metrics'},summary.map(function(item){
            return h('div',{className:'fingerprint-metric',key:item.k},[
              h('span',{key:'k'},[h('i',{style:{background:item.c},key:'c'}),item.k]),
              h('strong',{key:'v'},formatPct(item.v))
            ]);
          }))
        ])
      ]) : null
    ]);
  }

  namespace.ScoringComposition = ScoringComposition;
})();
