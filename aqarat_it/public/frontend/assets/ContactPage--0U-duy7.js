import{c as l,u as c,j as e,P as d,g as s,Q as h,a9 as p,aa as m,C as r,e as n,B as u,L as x}from"./index-BAgtT0oW.js";import{p as g,a as f}from"./api-Blc38GkL.js";/**
 * @license lucide-react v0.453.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const j=l("Mail",[["rect",{width:"20",height:"16",x:"2",y:"4",rx:"2",key:"18n3k1"}],["path",{d:"m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7",key:"1ocrg3"}]]);/**
 * @license lucide-react v0.453.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const v=l("MessageCircle",[["path",{d:"M7.9 20A9 9 0 1 0 4 16.1L2 22Z",key:"vv11sd"}]]);/**
 * @license lucide-react v0.453.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const y=l("Phone",[["path",{d:"M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z",key:"foiqr5"}]]);function w(){const o=c({queryKey:f.contact,queryFn:g.contact});return e.jsxs(e.Fragment,{children:[e.jsx(d,{title:s("Contact IT"),subtitle:s("We are here to help")}),e.jsx(h,{query:o,children:a=>{const i=[{icon:j,label:s("E-mail"),value:a.email,href:a.email?`mailto:${a.email}`:void 0},{icon:y,label:s("Phone / extension"),value:a.phone,href:a.phone?`tel:${a.phone}`:void 0},{icon:v,label:s("WhatsApp"),value:a.whatsapp,href:a.whatsapp?`https://wa.me/${a.whatsapp.replace(/\D/g,"")}`:void 0},{icon:p,label:s("Working hours"),value:a.working_hours},{icon:m,label:s("Support desk location"),value:a.location}].filter(t=>t.value);return e.jsxs("div",{className:"grid gap-6 lg:grid-cols-2",children:[e.jsx(r,{children:e.jsxs(n,{className:"space-y-4",children:[i.length===0&&e.jsx("p",{className:"text-muted-foreground",children:s("Contact details have not been set yet.")}),i.map(t=>e.jsxs("div",{className:"flex items-start gap-3",children:[e.jsx("span",{className:"grid size-9 shrink-0 place-items-center rounded-lg bg-primary-soft text-primary",children:e.jsx(t.icon,{className:"size-4"})}),e.jsxs("div",{className:"min-w-0",children:[e.jsx("div",{className:"text-meta font-semibold text-muted-foreground",children:t.label}),t.href?e.jsx("a",{className:"font-bold text-primary hover:underline",href:t.href,dir:"ltr",children:t.value}):e.jsx("div",{className:"whitespace-pre-line font-semibold",dir:"auto",children:t.value})]})]},t.label))]})}),e.jsx(r,{children:e.jsxs(n,{className:"space-y-3",children:[e.jsx("h2",{className:"text-title font-bold",children:s("Prefer a ticket?")}),e.jsx("p",{className:"text-muted-foreground",children:s("A ticket keeps the whole conversation in one place and lets you follow the progress.")}),e.jsx(u,{asChild:!0,children:e.jsx(x,{to:"/tickets/new",children:s("Submit a Ticket")})})]})})]})}})]})}export{w as ContactPage};
