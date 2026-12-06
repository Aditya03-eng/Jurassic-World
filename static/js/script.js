(() => {
    const motionQuery = window.matchMedia("(prefers-reduced-motion: reduce)");
    window.JW_REDUCED_MOTION = motionQuery.matches;

    function easeOutCubic(t) {
        return 1 - Math.pow(1 - t, 3);
    }

    function animateCounter(el, target, isCurrency) {
        if (!Number.isFinite(target) || target <= 0) return;
        const duration = 850;
        const start = performance.now();

        function step(now) {
            const elapsed = now - start;
            const progress = Math.min(elapsed / duration, 1);
            const current = target * easeOutCubic(progress);

            if (isCurrency) {
                el.textContent = `Revenue: $${current.toFixed(2)}`;
            } else {
                el.textContent = Math.round(current).toString();
            }

            if (progress < 1) {
                requestAnimationFrame(step);
            } else {
                el.textContent = isCurrency ? `Revenue: $${target.toFixed(2)}` : String(Math.round(target));
            }
        }

        requestAnimationFrame(step);
    }

    /* Ambient floating jungle spores & control-room embers */
    function initAmbientParticles() {
        const canvas = document.getElementById("ambientParticles");
        if (!canvas || window.JW_REDUCED_MOTION) return;

        const ctx = canvas.getContext("2d");
        if (!ctx) return;

        const count = window.innerWidth < 768 ? 12 : 28;
        const palette = [
            "rgba(52, 211, 153, 0.42)",
            "rgba(16, 185, 129, 0.30)",
            "rgba(245, 158, 11, 0.24)"
        ];

        let width = 0;
        let height = 0;
        let rafId = null;

        function resize() {
            width = canvas.width = window.innerWidth;
            height = canvas.height = window.innerHeight;
        }
        resize();
        window.addEventListener("resize", resize, { passive: true });

        const particles = Array.from({ length: count }, (_, idx) => ({
            x: Math.random() * width,
            y: Math.random() * height,
            r: 1.1 + Math.random() * 2.1,
            vx: (Math.random() - 0.5) * 0.25,
            vy: -0.15 - Math.random() * 0.28,
            color: palette[idx % palette.length],
            phase: Math.random() * Math.PI * 2
        }));

        function draw() {
            ctx.clearRect(0, 0, width, height);
            for (const p of particles) {
                p.phase += 0.016;
                p.x += p.vx + Math.sin(p.phase) * 0.1;
                p.y += p.vy;

                if (p.y < -10) {
                    p.y = height + 10;
                    p.x = Math.random() * width;
                }
                if (p.x < -10) p.x = width + 10;
                if (p.x > width + 10) p.x = -10;

                ctx.beginPath();
                ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
                ctx.fillStyle = p.color;
                ctx.fill();
            }
            rafId = requestAnimationFrame(draw);
        }

        document.addEventListener("visibilitychange", () => {
            if (document.hidden && rafId !== null) {
                cancelAnimationFrame(rafId);
                rafId = null;
            } else if (!document.hidden && rafId === null) {
                rafId = requestAnimationFrame(draw);
            }
        });

        rafId = requestAnimationFrame(draw);
    }

    /* Interactive 3D Geodesic Containment Dome + DNA Helix Hologram */
    function initHoloDome3D() {
        const canvas = document.getElementById("holoDome3D");
        if (!canvas) return;
        const ctx = canvas.getContext("2d");
        if (!ctx) return;

        let rotY = 0.4;
        let rotX = 0.32;
        let dragging = false;
        let lastX = 0;
        let lastY = 0;
        let rafId = null;

        function sizeCanvas() {
            const rect = canvas.getBoundingClientRect();
            const dpr = Math.min(window.devicePixelRatio || 1, 2);
            canvas.width = Math.max(260, Math.floor(rect.width * dpr));
            canvas.height = Math.max(165, Math.floor(rect.height * dpr));
            ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        }
        sizeCanvas();
        window.addEventListener("resize", sizeCanvas, { passive: true });

        // Build 3D geodesic dome latitude/longitude vertices
        const domeRings = 4;
        const domeSegs = 14;
        const domePts = [];
        for (let i = 0; i <= domeRings; i++) {
            const phi = (i / domeRings) * (Math.PI / 2);
            for (let j = 0; j < domeSegs; j++) {
                const theta = (j / domeSegs) * Math.PI * 2;
                domePts.push({
                    x: Math.cos(phi) * Math.cos(theta),
                    y: -Math.sin(phi) + 0.35,
                    z: Math.cos(phi) * Math.sin(theta),
                    ring: i,
                    seg: j
                });
            }
        }

        // Build inner 3D DNA double-helix points
        const dnaCount = 16;

        function project(x, y, z, w, h, scale) {
            const cosY = Math.cos(rotY);
            const sinY = Math.sin(rotY);
            const x1 = x * cosY - z * sinY;
            const z1 = x * sinY + z * cosY;

            const cosX = Math.cos(rotX);
            const sinX = Math.sin(rotX);
            const y2 = y * cosX - z1 * sinX;
            const z2 = y * sinX + z1 * cosX;

            const fov = 3.2;
            const depth = fov / (fov + z2 + 1.2);
            return {
                sx: w / 2 + x1 * scale * depth,
                sy: h / 2 + y2 * scale * depth,
                depth,
                z: z2
            };
        }

        function render() {
            const w = canvas.clientWidth || 300;
            const h = canvas.clientHeight || 175;
            const scale = Math.min(w, h) * 0.56;

            ctx.clearRect(0, 0, w, h);

            if (!dragging && !window.JW_REDUCED_MOTION) {
                rotY += 0.008;
            }

            // Project dome wireframe
            const projected = domePts.map((p) => project(p.x, p.y, p.z, w, h, scale));

            ctx.lineWidth = 1;
            for (let i = 0; i <= domeRings; i++) {
                for (let j = 0; j < domeSegs; j++) {
                    const idx = i * domeSegs + j;
                    const nextSeg = i * domeSegs + ((j + 1) % domeSegs);
                    const pA = projected[idx];
                    const pB = projected[nextSeg];

                    ctx.strokeStyle = i === 0
                        ? "rgba(52, 211, 153, 0.55)"
                        : "rgba(16, 185, 129, 0.24)";
                    ctx.beginPath();
                    ctx.moveTo(pA.sx, pA.sy);
                    ctx.lineTo(pB.sx, pB.sy);
                    ctx.stroke();

                    if (i < domeRings) {
                        const upIdx = (i + 1) * domeSegs + j;
                        const pUp = projected[upIdx];
                        ctx.strokeStyle = "rgba(16, 185, 129, 0.22)";
                        ctx.beginPath();
                        ctx.moveTo(pA.sx, pA.sy);
                        ctx.lineTo(pUp.sx, pUp.sy);
                        ctx.stroke();
                    }
                }
            }

            // Project inner rotating DNA double helix
            for (let k = 0; k < dnaCount; k++) {
                const t = (k / (dnaCount - 1)) * Math.PI * 2.4;
                const y = 0.26 - (k / (dnaCount - 1)) * 0.85;
                const r = 0.25;
                const x1 = Math.cos(t + rotY * 1.4) * r;
                const z1 = Math.sin(t + rotY * 1.4) * r;
                const x2 = Math.cos(t + rotY * 1.4 + Math.PI) * r;
                const z2 = Math.sin(t + rotY * 1.4 + Math.PI) * r;

                const a = project(x1, y, z1, w, h, scale);
                const b = project(x2, y, z2, w, h, scale);

                ctx.strokeStyle = "rgba(245, 158, 11, 0.42)";
                ctx.beginPath();
                ctx.moveTo(a.sx, a.sy);
                ctx.lineTo(b.sx, b.sy);
                ctx.stroke();

                ctx.fillStyle = "#34d399";
                ctx.beginPath();
                ctx.arc(a.sx, a.sy, 2.2 * a.depth, 0, Math.PI * 2);
                ctx.fill();

                ctx.fillStyle = "#f59e0b";
                ctx.beginPath();
                ctx.arc(b.sx, b.sy, 2.2 * b.depth, 0, Math.PI * 2);
                ctx.fill();
            }

            if (!window.JW_REDUCED_MOTION) {
                rafId = requestAnimationFrame(render);
            }
        }

        canvas.addEventListener("pointerdown", (e) => {
            dragging = true;
            lastX = e.clientX;
            lastY = e.clientY;
        });
        window.addEventListener("pointermove", (e) => {
            if (!dragging) return;
            const dx = e.clientX - lastX;
            const dy = e.clientY - lastY;
            lastX = e.clientX;
            lastY = e.clientY;
            rotY += dx * 0.012;
            rotX = Math.max(-0.3, Math.min(0.85, rotX + dy * 0.01));
            if (window.JW_REDUCED_MOTION) render();
        });
        window.addEventListener("pointerup", () => {
            dragging = false;
        });

        document.addEventListener("visibilitychange", () => {
            if (document.hidden && rafId !== null) {
                cancelAnimationFrame(rafId);
                rafId = null;
            } else if (!document.hidden && !window.JW_REDUCED_MOTION && rafId === null) {
                rafId = requestAnimationFrame(render);
            }
        });

        render();
    }

    /* 3D Perspective Tilt + Specular Highlight on Cards */
    function init3DTiltCards() {
        if (window.JW_REDUCED_MOTION || window.innerWidth < 768) return;

        document.querySelectorAll("[data-tilt]").forEach((card) => {
            card.addEventListener("mousemove", (e) => {
                const rect = card.getBoundingClientRect();
                const px = (e.clientX - rect.left) / rect.width;
                const py = (e.clientY - rect.top) / rect.height;
                const tiltY = (px - 0.5) * 6;
                const tiltX = (0.5 - py) * 6;

                card.style.setProperty("--mx", `${(px * 100).toFixed(1)}%`);
                card.style.setProperty("--my", `${(py * 100).toFixed(1)}%`);
                card.style.transform = `perspective(900px) rotateX(${tiltX.toFixed(2)}deg) rotateY(${tiltY.toFixed(2)}deg) translateY(-3px)`;
            });

            card.addEventListener("mouseleave", () => {
                card.style.transform = "";
            });
        });
    }

    /* Scroll Reveal Observer */
    function initScrollReveals() {
        const items = document.querySelectorAll(".reveal-on-scroll");
        if (!items.length) return;

        if (window.JW_REDUCED_MOTION || !("IntersectionObserver" in window)) {
            items.forEach((el) => el.classList.add("is-visible"));
            return;
        }

        const observer = new IntersectionObserver(
            (entries) => {
                entries.forEach((entry) => {
                    if (entry.isIntersecting) {
                        entry.target.classList.add("is-visible");
                        observer.unobserve(entry.target);
                    }
                });
            },
            { threshold: 0.08, rootMargin: "0px 0px -24px 0px" }
        );

        items.forEach((el, idx) => {
            el.style.setProperty("--reveal-delay", `${Math.min((idx % 6) * 55, 275)}ms`);
            observer.observe(el);
        });
    }

    /* Live Control-Room UTC/Local Clock */
    function initHudClock() {
        const clock = document.getElementById("hudClock");
        if (!clock) return;
        function update() {
            const now = new Date();
            clock.textContent = now.toLocaleTimeString([], {
                hour: "2-digit",
                minute: "2-digit",
                second: "2-digit"
            });
        }
        update();
        setInterval(update, 1000);
    }

    document.addEventListener("DOMContentLoaded", () => {
        const sidebar = document.getElementById("sidebar");
        const sidebarBackdrop = document.getElementById("sidebarBackdrop");
        const menuToggle = document.getElementById("menuToggle");
        const pageLoader = document.getElementById("pageLoader");

        function toggleSidebar(forceOpen) {
            if (!sidebar) return;
            const shouldOpen = typeof forceOpen === "boolean" ? forceOpen : !sidebar.classList.contains("open");
            sidebar.classList.toggle("open", shouldOpen);
            if (sidebarBackdrop) sidebarBackdrop.classList.toggle("open", shouldOpen);
        }

        if (menuToggle && sidebar) {
            menuToggle.addEventListener("click", () => toggleSidebar());
        }
        if (sidebarBackdrop) {
            sidebarBackdrop.addEventListener("click", () => toggleSidebar(false));
        }

        // Animate dashboard counters, occupancy bars, and SVG radial gauges
        if (!window.JW_REDUCED_MOTION) {
            document.querySelectorAll("[data-count]").forEach((el) => {
                const target = parseInt(el.dataset.count, 10);
                if (Number.isFinite(target) && target > 0) {
                    animateCounter(el, target, false);
                }
            });

            document.querySelectorAll("[data-count-currency]").forEach((el) => {
                const target = parseFloat(el.dataset.countCurrency);
                if (Number.isFinite(target) && target > 0) {
                    animateCounter(el, target, true);
                }
            });

            document.querySelectorAll(".progress-fill[data-progress]").forEach((bar) => {
                const targetWidth = bar.dataset.progress;
                bar.style.width = "0%";
                requestAnimationFrame(() => {
                    requestAnimationFrame(() => {
                        bar.style.width = `${targetWidth}%`;
                    });
                });
            });

            document.querySelectorAll(".sector-ring-fill[data-ring-pct]").forEach((circle) => {
                const pct = Math.max(0, Math.min(100, parseFloat(circle.dataset.ringPct) || 0));
                const radius = parseFloat(circle.getAttribute("r")) || 30;
                const circumference = 2 * Math.PI * radius;
                circle.style.strokeDasharray = `${circumference}`;
                circle.style.strokeDashoffset = `${circumference}`;
                requestAnimationFrame(() => {
                    requestAnimationFrame(() => {
                        circle.style.strokeDashoffset = `${circumference * (1 - pct / 100)}`;
                    });
                });
            });
        }

        // Top loading progress sweep on navigation & forms
        if (pageLoader) {
            window.addEventListener("pageshow", () => {
                pageLoader.classList.remove("active");
            });

            document.querySelectorAll("a[href]").forEach((link) => {
                link.addEventListener("click", (e) => {
                    const href = link.getAttribute("href");
                    if (
                        !href ||
                        href.startsWith("#") ||
                        link.target === "_blank" ||
                        e.metaKey ||
                        e.ctrlKey ||
                        e.shiftKey ||
                        e.altKey
                    ) {
                        return;
                    }
                    pageLoader.classList.add("active");
                });
            });
        }

        document.querySelectorAll("form").forEach((form) => {
            form.addEventListener("submit", () => {
                if (pageLoader) pageLoader.classList.add("active");
                const submitBtn = form.querySelector('button[type="submit"]');
                if (submitBtn) submitBtn.classList.add("is-loading");
            });
        });

        function openModal(modal) {
            if (!modal) return;
            modal.classList.add("open");
            const firstInput = modal.querySelector("input:not([type='hidden']), select, textarea");
            if (firstInput) {
                setTimeout(() => firstInput.focus(), 120);
            }
        }

        document.querySelectorAll("[data-open-modal]").forEach((btn) => {
            btn.addEventListener("click", () => {
                openModal(document.getElementById(btn.dataset.openModal));
            });
        });

        document.querySelectorAll("[data-close-modal]").forEach((btn) => {
            btn.addEventListener("click", () => {
                const modal = btn.closest(".modal-backdrop");
                if (modal) modal.classList.remove("open");
            });
        });

        document.querySelectorAll(".modal-backdrop").forEach((backdrop) => {
            backdrop.addEventListener("click", (e) => {
                if (e.target === backdrop) backdrop.classList.remove("open");
            });
        });

        document.addEventListener("keydown", (e) => {
            if (e.key === "Escape") {
                document.querySelectorAll(".modal-backdrop.open").forEach((modal) => {
                    modal.classList.remove("open");
                });
                toggleSidebar(false);
            }
        });

        const editModal = document.getElementById("editModal");
        const editForm = document.getElementById("editForm");
        if (editModal && editForm) {
            document.querySelectorAll(".btn-edit-row").forEach((btn) => {
                btn.addEventListener("click", () => {
                    editForm.action = btn.dataset.action;
                    const fields = JSON.parse(btn.dataset.fields || "{}");
                    Object.entries(fields).forEach(([name, value]) => {
                        const input = editForm.querySelector(`[name="${name}"]`);
                        if (input) {
                            input.value = value === null || value === undefined ? "" : String(value);
                        }
                    });
                    openModal(editModal);
                });
            });
        }

        const deleteModal = document.getElementById("deleteModal");
        const deleteForm = document.getElementById("deleteForm");
        const deleteLabel = document.getElementById("deleteTargetLabel");
        if (deleteModal && deleteForm && deleteLabel) {
            document.querySelectorAll(".btn-delete-row").forEach((btn) => {
                btn.addEventListener("click", () => {
                    deleteForm.action = btn.dataset.action;
                    deleteLabel.textContent = btn.dataset.label || "this record";
                    openModal(deleteModal);
                });
            });
        }

        document.querySelectorAll(".flash-close").forEach((btn) => {
            btn.addEventListener("click", () => {
                const flash = btn.closest(".flash");
                if (!flash) return;
                flash.classList.add("dismissing");
                setTimeout(() => flash.remove(), 200);
            });
        });

        initAmbientParticles();
        initHoloDome3D();
        init3DTiltCards();
        initScrollReveals();
        initHudClock();
    });
})();
