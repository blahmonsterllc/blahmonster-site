'use client';

import { useEffect } from 'react';
import { usePathname } from 'next/navigation';

// One small client island that drives every scroll and pointer effect on the
// public site. Markup stays server-rendered and readable without JS; this
// only adds motion on top:
//   [data-reveal]  fades/slides in when scrolled into view
//   [data-count]   counts up from 0 to its number when visible
//   [data-tilt]    tilts toward the pointer and tracks a spotlight
//   .scroll-progress  fills as the page scrolls
//   html.is-scrolled  set once the page has scrolled (the nav's hairline)
export default function MotionRoot() {
	const pathname = usePathname();

	useEffect(() => {
		const root = document.documentElement;
		root.classList.add('js-motion');
		const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
		const cleanups: Array<() => void> = [];

		// Reveal on scroll
		const revealEls = Array.from(document.querySelectorAll<HTMLElement>('[data-reveal]'));
		const countEls = Array.from(document.querySelectorAll<HTMLElement>('[data-count]'));

		const runCount = (el: HTMLElement) => {
			if (el.dataset.counted) return;
			el.dataset.counted = '1';
			const target = Number(el.dataset.count);
			if (!Number.isFinite(target) || reduce) return;
			const prefix = el.dataset.prefix ?? '';
			const suffix = el.dataset.suffix ?? '';
			const duration = 1400;
			const start = performance.now();
			const fmt = new Intl.NumberFormat('en-US');
			const step = (now: number) => {
				const t = Math.min(1, (now - start) / duration);
				const eased = 1 - Math.pow(1 - t, 4);
				el.textContent = prefix + fmt.format(Math.round(target * eased)) + suffix;
				if (t < 1) requestAnimationFrame(step);
			};
			requestAnimationFrame(step);
		};

		if (reduce || !('IntersectionObserver' in window)) {
			revealEls.forEach((el) => el.classList.add('is-in'));
		} else {
			const io = new IntersectionObserver(
				(entries) => {
					for (const entry of entries) {
						if (!entry.isIntersecting) continue;
						const el = entry.target as HTMLElement;
						el.classList.add('is-in');
						if (el.dataset.count) runCount(el);
						el.querySelectorAll<HTMLElement>('[data-count]').forEach(runCount);
						io.unobserve(el);
					}
				},
				{ rootMargin: '0px 0px -8% 0px', threshold: 0.12 }
			);
			revealEls.forEach((el) => io.observe(el));
			countEls.forEach((el) => {
				if (!el.closest('[data-reveal]')) io.observe(el);
			});
			cleanups.push(() => io.disconnect());
		}

		// Scroll progress bar
		const bar = document.querySelector<HTMLElement>('.scroll-progress');
		if (bar) {
			let ticking = false;
			const update = () => {
				ticking = false;
				const max = document.documentElement.scrollHeight - window.innerHeight;
				const p = max > 0 ? window.scrollY / max : 0;
				bar.style.transform = `scaleX(${p.toFixed(4)})`;
			};
			const onScroll = () => {
				if (!ticking) {
					ticking = true;
					requestAnimationFrame(update);
				}
			};
			update();
			window.addEventListener('scroll', onScroll, { passive: true });
			window.addEventListener('resize', onScroll);
			cleanups.push(() => {
				window.removeEventListener('scroll', onScroll);
				window.removeEventListener('resize', onScroll);
			});
		}

		// A hairline under the sticky nav once the page has scrolled.
		const markScrolled = () => root.classList.toggle('is-scrolled', window.scrollY > 8);
		markScrolled();
		window.addEventListener('scroll', markScrolled, { passive: true });
		cleanups.push(() => window.removeEventListener('scroll', markScrolled));

		// Pointer tilt + spotlight
		if (!reduce && window.matchMedia('(hover: hover)').matches) {
			document.querySelectorAll<HTMLElement>('[data-tilt]').forEach((card) => {
				const max = Number(card.dataset.tilt) || 6;
				const move = (e: PointerEvent) => {
					const r = card.getBoundingClientRect();
					const x = (e.clientX - r.left) / r.width;
					const y = (e.clientY - r.top) / r.height;
					card.style.setProperty('--mx', `${(x * 100).toFixed(1)}%`);
					card.style.setProperty('--my', `${(y * 100).toFixed(1)}%`);
					card.style.setProperty('--ry', `${((x - 0.5) * max * 2).toFixed(2)}deg`);
					card.style.setProperty('--rx', `${((0.5 - y) * max * 2).toFixed(2)}deg`);
				};
				const leave = () => {
					card.style.setProperty('--rx', '0deg');
					card.style.setProperty('--ry', '0deg');
				};
				card.addEventListener('pointermove', move);
				card.addEventListener('pointerleave', leave);
				cleanups.push(() => {
					card.removeEventListener('pointermove', move);
					card.removeEventListener('pointerleave', leave);
				});
			});
		}

		return () => cleanups.forEach((fn) => fn());
	}, [pathname]);

	return null;
}
