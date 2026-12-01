"use strict";

const el = id => document.getElementById(id);
const nombre = new Intl.NumberFormat("fr-FR");
const dates = new Intl.DateTimeFormat("fr-FR", {dateStyle:"short", timeZone:"UTC"});
const date = value => dates.format(new Date(value+"T00:00:00Z"));
const exemples = {
  "essai-p1":"Sous combien de temps prend-on en charge une urgence rouge ?",
  "essai-hors":"Quel délai de prise en charge P1 au Siège Azur ?",
  "essai-absence":"Quel taux de TVA appliquer à une facture de désamiantage ?",
};

async function charger(route, options) {
  const res = await fetch(route,options);
  const data = await res.json();
  if (!res.ok) throw new Error(data.erreur || "La recherche a échoué.");
  return data;
}

function option(select,valeur,texte) {
  const item = new Option(texte,valeur);
  select.add(item);
}

async function initialiser() {
  const e = await charger("/api/etat");
  for (const [profil,libelle] of Object.entries(e.profils)) option(el("profil"),profil,libelle);
  option(el("arrete"),e.actuel,date(e.actuel));
  option(el("arrete"),e.precedent,date(e.precedent));
  el("total-docs").textContent = nombre.format(e.volume.documents);
  el("total-passages").textContent = nombre.format(e.volume.passages);
  el("total-sites").textContent = nombre.format(e.volume.sites);
  el("option-llm").hidden = !e.llm;
}

function statut(message,classe) {
  const node=el("etat");
  node.hidden = !message;
  node.className = "etat "+classe;
  node.textContent = message;
}

function rendre(data) {
  const s = data.source;
  statut(s ? "Source citée" : "À vérifier",s ? "" : "prudent");
  el("reponse").textContent = s ? "La règle applicable figure dans le passage ci-dessous." : data.reponse;
  el("source").hidden = !s;
  el("statut-technique").textContent = s ? data.moteur : "";
  if (!s) return;
  el("source-ref").textContent = s.ref+" · "+s.perimetre;
  el("source-titre").textContent = s.titre;
  el("version").textContent = "Version "+s.version;
  el("source-repere").textContent = s.section+" · En vigueur depuis le "+date(s.effet);
  el("extrait").textContent = s.extrait;
}

const boutonRecherche=el("formulaire").querySelector("button");
let recherche;
function viderSource() {
  el("source").hidden=true;
  for (const id of ["source-ref","source-titre","version","source-repere","extrait","statut-technique"])
    el(id).textContent="";
}

el("formulaire").addEventListener("submit",async event => {
  event.preventDefault();
  recherche?.abort();
  const controleur=new AbortController();
  recherche=controleur;
  boutonRecherche.disabled=true;
  viderSource();
  statut("","");
  el("reponse").textContent="Recherche dans le corpus…";
  try {
    const data=await charger("/api/recherche",{
      method:"POST", headers:{"Content-Type":"application/json"},
      signal:controleur.signal,
      body:JSON.stringify({question:el("question").value, profil:el("profil").value,
        arrete:el("arrete").value, llm:!el("option-llm").hidden && el("llm").checked}),
    });
    if (recherche===controleur) rendre(data);
  } catch (error) {
    if (recherche!==controleur || error.name==="AbortError") return;
    el("reponse").textContent=error.message;
    statut("Recherche indisponible","prudent");
  } finally {
    if (recherche===controleur) {
      recherche=undefined;
      boutonRecherche.disabled=false;
    }
  }
});

for (const [id,question] of Object.entries(exemples)) el(id).addEventListener("click",() => {
  if (id==="essai-hors") el("profil").value="atlas";
  el("question").value=question;
  el("formulaire").requestSubmit();
});

for (const id of ["profil","arrete"]) el(id).addEventListener("change",() => {
  recherche?.abort();
  recherche=undefined;
  boutonRecherche.disabled=false;
  viderSource();
  el("reponse").textContent="Relancez la recherche avec ce contexte.";
  statut("","");
});

function element(tag, texte, classe) {
  const noeud=document.createElement(tag);
  if (texte !== undefined) noeud.textContent=texte;
  if (classe) noeud.className=classe;
  return noeud;
}

function afficherMesures(d) {
  const groupe=d.groupes["réponse"];
  const jeu=[
    [d.questions,"Questions de recette"],
    [groupe.rag+" / "+groupe.total,"Bonnes sources avec le RAG"],
    [d.groupes["sans source"].rag+" / 10","Abstentions sans source"],
    [d.groupes["hors périmètre"].rag+" / 10","Requêtes hors site bloquées"],
  ];
  el("resume").replaceChildren(...jeu.map(([v,t]) => {
    const node=element("section",undefined,"carte");
    node.append(element("p",v,"valeur"), element("p",t));
    return node;
  }));
  el("comparaison").replaceChildren();
  for (const [t,v,classe] of [["Mots-clés",groupe.mots_cles,""],["RAG avec citation",groupe.rag,"rag"]]) {
    const row=element("div",undefined,"mesure");
    const label=element("div",undefined,"legende");
    label.append(element("span",t),element("strong",v+" sur "+groupe.total));
    const bar=element("progress",undefined,classe);
    bar.max=groupe.total;
    bar.value=v;
    bar.setAttribute("aria-label",t);
    row.append(label,bar);
    el("comparaison").append(row);
  }
  el("charge").replaceChildren(...d.charge.map(r => {
    const tr=element("tr");
    tr.append(element("td",r.utilisateurs_simultanes),element("td",r["requêtes"]),
      element("td",nombre.format(r.p95_ms)+" ms"));
    return tr;
  }));
  const version=d.versions;
  el("preuve-version").textContent = "Changement vérifié sur "+version.apres.ref+
    " · version "+version.avant.version+" avant le "+date(version.apres.effet)+
    ", version "+version.apres.version+" après la mise à jour.";
  el("limite").textContent = "Évaluation sur cas fictifs. Le test sous charge mesure le moteur documentaire, hors génération LLM et interface.";
}

let mesures;
async function page(vue) {
  const afficheMesures=vue==="mesures";
  el("mesures").hidden=!afficheMesures;
  el("assistant").hidden=afficheMesures;
  for (const name of ["assistant","mesures"]) {
    const tab=el("nav-"+name);
    tab.classList.toggle("nav-actif",name===vue);
    if (name===vue) tab.setAttribute("aria-current","page");
    else tab.removeAttribute("aria-current");
  }
  if (!afficheMesures) return;
  try {
    if (!mesures) mesures=await charger("/api/evaluation");
    afficherMesures(mesures);
  } catch (e) { el("limite").textContent=e.message; }
}
el("nav-assistant").addEventListener("click",() => page("assistant"));
el("nav-mesures").addEventListener("click",() => page("mesures"));
initialiser().catch(e=>{el("reponse").textContent=e.message;});
