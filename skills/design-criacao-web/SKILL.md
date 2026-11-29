---
name: design-criacao-web
description: >-
  Especialista em UI/UX, identidade visual, arquitetura CSS, tipografia, design systems,
  acessibilidade (WCAG AA/AAA) e geração de páginas/aplicações web modernas e responsivas
  (HTML5 semântico, CSS3 Flexbox/Grid/variáveis CSS, JavaScript ES6+, React e Tailwind CSS).
  Gatilhos: "crie uma landing page", "desenvolva uma página HTML", "melhore o design/UI",
  "criar interface responsiva", "design system e tokens CSS", "gerar dashboard web".
---

# Design e Criação de Páginas Web (UI/UX + Frontend Moderno)

## 1. Princípios de Design & UI/UX
- **Hierarquia Visual Clara:** definir paleta coerente (fundo, superfície elevada, borda sutil, texto primário/secundário e no máximo 1–2 cores de destaque), escala tipográfica intencional (`clamp()` para títulos responsivos) e espaçamento consistente (escala base 4px/8px).
- **Contraste e Acessibilidade (WCAG):** garantir contraste mínimo de `4.5:1` para texto normal e `3:1` para texto grande/componentes, foco visível de teclado (`:focus-visible`), labels acessíveis (`aria-label`, HTML semântico `<header>`, `<main>`, `<section>`, `<nav>`) e `prefers-reduced-motion`.
- **Responsividade Real:** projetar para desktop, tablet e mobile (`@media`, CSS Grid `auto-fit`/`minmax`, zero overflow horizontal em 360px).
- **Estados Completos de UI:** sempre contemplar *hover*, *active*, *focus*, *disabled*, estados vazios (*empty state*), carregamento (*loading/skeleton*) e erro claro ao usuário.

## 2. Stack e Modos de Entrega
- **HTML5 Standalone Autocontido (`index.html`):** HTML semântico + `<style>` moderno (CSS variables, Grid/Flexbox) + `<script>` ES6+ modularizado sem etapa obrigatória de compilação — ideal para portais, ferramentas offline e GitHub Pages.
- **Aplicações Web Modernas (`React + TypeScript + Tailwind CSS`):** componentização limpa, tokens compartilhados e separação entre camada de API/estado e UI.

## 3. Segurança Frontend
- **Prevenção de XSS:** nunca injetar dados externos ou entrada do usuário diretamente via `innerHTML` sem sanitização rigorosa (preferir `textContent` / DOM builders seguros ou `DOMPurify`).
- **Segredos no Cliente:** jamais embutir chaves privadas ou tokens administrativos em HTML/JS público; caso haja integração com API que exija chave do usuário, ler via configuração em memória/`localStorage` ou proxy backend.
- **Validação Visual:** após gerar a página, abrir em navegador headless ou servidor local (`python -m http.server`) para validar zero erros de console, layout em mobile/desktop e contrastes.

## 4. Exemplos de Uso
- *"Crie uma página institucional moderna e responsiva para escritório de advocacia em `index.html` autocontido com modo escuro/claro, seção de áreas de atuação e formulário validado."*
- *"Refatore esta interface React/Tailwind aplicando tokens visuais consistentes, contraste WCAG AA e estados completos de carregamento e erro."*
