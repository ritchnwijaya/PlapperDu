<template>
  <div class="chart-wrapper">
    <div class="chart-controls">
        <button 
            :class="{ active: mode === 'words' }" 
            @click="mode = 'words'"
        >
            {{ $t('progress.chart.modes.words') }}
        </button>
        <button 
            :class="{ active: mode === 'combos' }" 
            @click="mode = 'combos'"
        >
            {{ $t('progress.chart.modes.combos') }}
        </button>
        <button 
            :class="{ active: mode === 'mlu' }" 
            @click="mode = 'mlu'"
        >
            {{ $t('progress.chart.modes.mlu') }}
        </button>
    </div>
    
    <div class="mini-stats" v-if="processedStats.labels.length > 0 && mode !== 'mlu'">
        <span class="stat-text" v-if="mode === 'words'" v-html="$t('progress.chart.stats.wordsLastWeek', { count: processedStats.wordsLastWeek })"></span>
        <span class="stat-text" v-else-if="mode === 'combos'" v-html="$t('progress.chart.stats.combosLastWeek', { count: processedStats.combosLastWeek })"></span>
    </div>

    <div class="canvas-container">
        <Line 
            v-if="processedStats.labels.length > 0 && !(mode === 'mlu' && processedStats.totalCombos < 10)" 
            :data="chartData" 
            :options="chartOptions" 
        />

        <div v-else-if="mode === 'mlu' && processedStats.totalCombos < 10" class="info-box">
            <p><strong>{{ $t('progress.chart.info.notEnoughData') }}</strong></p>
            <p>{{ $t('progress.chart.info.mluDesc') }}</p>
            <p style="font-size: 0.85rem; margin-top: 10px; color: #999;">{{ $t('progress.chart.info.current', { current: processedStats.totalCombos }) }}</p>
        </div>

        <div v-else-if="processedStats.labels.length === 0" class="info-box">
            <p><strong>{{ $t('progress.chart.info.noData') }}</strong></p>
            <p>{{ $t('progress.chart.info.noDataDesc') }}</p>
        </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler 
} from 'chart.js';
import { Line } from 'vue-chartjs';
import { useAssessmentStore } from '~/stores/assessmentStore';
import { useI18n } from 'vue-i18n';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend, Filler);

const { t } = useI18n();
const props = defineProps(['childId']);
const store = useAssessmentStore();
const rawData = ref([]);

const mode = ref('words'); 

async function loadGraphData() {
    if (!props.childId) return;
    rawData.value = await store.fetchGrowthData(props.childId);
}

onMounted(loadGraphData);
watch(() => props.childId, loadGraphData);

const processedStats = computed(() => {
    if (!rawData.value.length) return { 
        labels: [], wordData: [], comboData: [], mluData: [], 
        wordsLastWeek: 0, combosLastWeek: 0, totalCombos: 0 
    };

    const timeline = {}; 
    const uniqueWords = new Set();
    const uniqueCombos = new Set();

    const sortedData = [...rawData.value].sort((a, b) => new Date(a.date) - new Date(b.date));

    sortedData.forEach(entry => {
        const date = entry.date;
        if (entry.type === 'word') uniqueWords.add(entry.content.toLowerCase());
        else if (entry.type === 'combo') uniqueCombos.add(entry.content.toLowerCase());

        timeline[date] = {
            wordCount: uniqueWords.size,
            comboCount: uniqueCombos.size,
            combos: new Set(uniqueCombos) 
        };
    });

    const labels = Object.keys(timeline).sort();
    const wordData = [];
    const comboData = [];
    const mluData = [];

    labels.forEach(date => {
        const dayStats = timeline[date];
        wordData.push(dayStats.wordCount);
        comboData.push(dayStats.comboCount);

        if (dayStats.comboCount >= 10) {
            const allCombosArray = Array.from(dayStats.combos);
            const last10Combos = allCombosArray.slice(-10);
            let totalWordsInCombos = 0;
            let sentenceCount = 0;

            last10Combos.forEach(sentence => {
                if (sentence.trim()) {
                    const length = sentence.trim().split(/\s+/).length;
                    totalWordsInCombos += length;
                    sentenceCount++;
                }
            });
            const mlu = sentenceCount > 0 ? (totalWordsInCombos / sentenceCount).toFixed(2) : null;
            mluData.push(mlu);
        } else {
            mluData.push(null);
        }
    });

    let wordsLastWeek = 0;
    let combosLastWeek = 0;
    const totalCombos = comboData.length > 0 ? comboData[comboData.length - 1] : 0;

    if (wordData.length > 0) {
        const currentTotalWords = wordData[wordData.length - 1];
        const currentTotalCombos = comboData[comboData.length - 1];
        
        const today = new Date();
        const sevenDaysAgo = new Date();
        sevenDaysAgo.setDate(today.getDate() - 7);
        const limitDateStr = sevenDaysAgo.toISOString().split('T')[0];

        let pastWords = 0;
        let pastCombos = 0;

        for (let i = labels.length - 1; i >= 0; i--) {
            if (labels[i] <= limitDateStr) {
                pastWords = wordData[i];
                pastCombos = comboData[i];
                break;
            }
        }
        wordsLastWeek = currentTotalWords - pastWords;
        combosLastWeek = currentTotalCombos - pastCombos;
    }

    return { labels, wordData, comboData, mluData, wordsLastWeek, combosLastWeek, totalCombos };
});

const chartData = computed(() => {
    const stats = processedStats.value;

    if (mode.value === 'words') {
        return {
            labels: stats.labels,
            datasets: [{
                label: t('progress.chart.modes.labelWords'), 
                backgroundColor: 'rgba(74, 144, 226, 0.1)', 
                borderColor: '#3F60AF', 
                pointBackgroundColor: '#fff',
                pointBorderColor: '#5582EC',
                pointBorderWidth: 2,
                pointRadius: 4,
                data: stats.wordData,
                tension: 0.4, 
                fill: true
            }]
        };
    } 
    else if (mode.value === 'combos') {
        return {
            labels: stats.labels,
            datasets: [{
                label: t('progress.chart.modes.labelCombos'),
                backgroundColor: 'rgba(255, 152, 0, 0.1)', 
                borderColor: '#FF9800', 
                pointBackgroundColor: '#fff',
                pointBorderColor: '#FF9800',
                pointBorderWidth: 2,
                pointRadius: 4,
                data: stats.comboData,
                tension: 0.4,
                fill: true
            }]
        };
    } 
    else {
        const filteredPoints = stats.labels
            .map((label, index) => ({ label: label, value: stats.mluData[index] }))
            .filter(point => point.value !== null);

        return {
            labels: filteredPoints.map(p => p.label),
            datasets: [{
                label: t('progress.chart.modes.labelMlu'),
                backgroundColor: 'rgba(156, 39, 176, 0.1)', 
                borderColor: '#9C27B0', 
                pointBackgroundColor: '#fff',
                pointBorderColor: '#9C27B0',
                pointBorderWidth: 2,
                pointRadius: 4,
                data: filteredPoints.map(p => p.value),
                tension: 0.4,
                fill: true
            }]
        };
    }
});

const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
        legend: { 
            display: false // Hide legend as tabs act as legend
        },
        tooltip: {
            mode: 'index',
            intersect: false,
            backgroundColor: 'rgba(255, 255, 255, 0.95)',
            titleColor: '#333',
            bodyColor: '#666',
            borderColor: '#eee',
            borderWidth: 1,
            padding: 10,
            cornerRadius: 8,
            displayColors: true,
            boxPadding: 4
        }
    },
    scales: {
        y: { 
            beginAtZero: true,
            border: { display: false }, // No axis line
            grid: {
                color: '#f0f0f0',
                tickLength: 0
            },
            ticks: {
                precision: 0,
                color: '#999',
                font: { size: 11 }
            }
        },
        x: {
            grid: { display: false }, // Cleaner look
            ticks: {
                color: '#999',
                font: { size: 11 },
                maxRotation: 0,
                autoSkip: true,
                maxTicksLimit: 6
            }
        }
    },
    elements: {
        line: { borderWidth: 3 }
    }
};
</script>

<style lang="scss" scoped>
@use '~/assets/css/progresschart-component.scss';
</style>