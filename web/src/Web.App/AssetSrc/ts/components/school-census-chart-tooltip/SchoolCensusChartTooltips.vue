<script setup lang="ts">
import { SchoolCensusChartTooltip } from "@/main";
import type { FocusSource, SchoolCensusChartTooltipsProps, SchoolCensusChartTooltipPropsData } from ".";
import { onMounted, onUnmounted, ref } from "vue";

const { data } = defineProps<SchoolCensusChartTooltipsProps>();
const tooltipX = ref(0);
const tooltipY = ref(0);
const datum = ref<SchoolCensusChartTooltipPropsData | null>(null);
const focusSource = ref<FocusSource>();
const keyAttribute = "data-key";

const eventListenerMouseEnter = (e: MouseEvent, d: SchoolCensusChartTooltipPropsData) => {
  const tooltipOffset = 10;
  const x = e.clientX + tooltipOffset;
  const y = e.clientY + window.scrollY + tooltipOffset;

  datum.value = d;
  tooltipX.value = x;
  tooltipY.value = y;
  focusSource.value = "mouse";
};

const eventListenerElementFocus = (e: Event, d: SchoolCensusChartTooltipPropsData) => {
  const rect = (e.target as Element).getBoundingClientRect();
  const x = rect.right + 18;
  const y = rect.top + window.scrollY + 6;

  datum.value = d;
  tooltipX.value = x;
  tooltipY.value = y;
  focusSource.value = "keyboard";
};

const eventListenerExit = () => {
  datum.value = null;
};

const addMouseListeners = (el: SVGGeometryElement, d: SchoolCensusChartTooltipPropsData) => {
  el.addEventListener("mouseenter", (e) => eventListenerMouseEnter(e, d));
  el.addEventListener("mouseleave", eventListenerExit);
};

const addFocusListeners = (el: Element, d: SchoolCensusChartTooltipPropsData) => {
  el.addEventListener("focus", (e) => eventListenerElementFocus(e, d));
  el.addEventListener("blur", eventListenerExit);
};

const removeMouseListeners = (el: SVGGeometryElement, d: SchoolCensusChartTooltipPropsData) => {
  el.removeEventListener("mouseenter", (e) => eventListenerMouseEnter(e, d));
  el.removeEventListener("mouseleave", eventListenerExit);
};

const removeFocusListeners = (el: Element, d: SchoolCensusChartTooltipPropsData) => {
  el.removeEventListener("focus", (e) => eventListenerElementFocus(e, d));
  el.removeEventListener("blur", eventListenerExit);
};

const findDatum = (el: Element): SchoolCensusChartTooltipPropsData | undefined => {
  const key = el.getAttribute(keyAttribute);
  if (!key) return undefined;

  return data.find((d) => d.urn === key);
};

onMounted(() => {
  const elements = document.querySelectorAll(`[${keyAttribute}]`);

  elements.forEach((el) => {
    const datum = findDatum(el);
    if (!datum) {
      return;
    }

    switch (el.tagName.toLowerCase()) {
      case "rect":
        addMouseListeners(el as SVGGeometryElement, datum);
        break;
      case "a":
        addFocusListeners(el, datum);
        break;
    }
  });
});

onUnmounted(() => {
  const elements = document.querySelectorAll(`[${keyAttribute}]`);

  elements.forEach((el) => {
    const datum = findDatum(el);
    if (!datum) {
      return;
    }

    switch (el.tagName.toLowerCase()) {
      case "rect":
        removeMouseListeners(el as SVGGeometryElement, datum);
        break;
      case "a":
        removeFocusListeners(el, datum);
        break;
    }
  });
});

defineOptions({
  name: "SchoolCensusChartTooltips",
});
</script>

<template>
  <Teleport to="body">
    <SchoolCensusChartTooltip :datum="datum" :x="tooltipX" :y="tooltipY" :focus-source="focusSource" />
  </Teleport>
</template>
