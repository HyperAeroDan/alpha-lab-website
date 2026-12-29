(function(){var v=document.getElementById("banner"),b=document.getElementById("film");
function label(){b.textContent=v.paused?"Play video":"Pause video"}
v.addEventListener("play",label);v.addEventListener("pause",label);
b.addEventListener("click",function(){if(v.paused)v.play();else v.pause()});
b.hidden=false;label();
if(!matchMedia("(prefers-reduced-motion: reduce)").matches&&!(navigator.connection&&navigator.connection.saveData)){var p=v.play();if(p)p.catch(label)}})();
