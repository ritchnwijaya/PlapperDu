import { defineStore } from 'pinia';
import { SBE_DATA } from '~/utils/sbeData';
import { useChildrenStore } from '~/stores/childrenStore';


export const useAssessmentStore = defineStore('assessment', {
    state: () => ({
        activeTestType: null, 
        spokenWords: [],
        wordCombinations: [], 
        grammarAnswers: {},   
        isCombinationUnlocked: false,
        lastResult: null
    }),
    
    getters: {
        currentTestType: (state) => state.activeTestType,

        currentWordList: (state) => {
            if (!state.activeTestType || !SBE_DATA[state.activeTestType]) return [];
            return SBE_DATA[state.activeTestType].words.map((w, i) => ({ id: i, word: w }));
        },

        grammarQuestions: (state) => {
            if (!state.activeTestType || !SBE_DATA[state.activeTestType]) return [];
            return SBE_DATA[state.activeTestType].grammarQuestions || [];
        }
    },

    actions: {
        startTest(type) {
            this.activeTestType = type;
            this.clearAssessment();
        },

        async submitAssessment(results) {
            const {api} = useApiClient();
            const childrenStore = useChildrenStore();
            const child = childrenStore.activeChild; 
            const childId = childrenStore.activeChildId; // Get ID explicitly
            
            // 1. Calculate Score & Status
            const scoreData = this.calculateScore(results, child);

            // --- NEW: AUTO-UNLOCK LOGIC ---
            // If the test result says the child uses combinations, unlock it globally immediately.
            if (scoreData.usesCombinations) {
                if (childId) {
                    localStorage.setItem(`combo_unlocked_${childId}`, 'true');
                }
            }
            // ------------------------------

            const payload = {
                assessment_type: this.activeTestType.toUpperCase(), 
                child_id: childId,
                child_age_months: scoreData.childAge, 
                
                spoken_words: results.words,      
                manual_words: results.manualWords, 
                word_combinations: results.manualCombos, 
                grammar_answers: results.grammar,
                
                uses_combinations: scoreData.usesCombinations,
                
                total_score: scoreData.totalScore,
                grammar_score: scoreData.grammarScore,
                vocabulary_score: results.vocabulary_score || scoreData.vocabScore,
                result_status: scoreData.status 
            };

            try {
                await api.post('progress/submit/', payload);
                this.lastResult = scoreData;
                this.clearAssessment();
                return scoreData;
            } catch (error) {
                console.error("Error submitting assessment:", error);
                throw error;
            }
        },

        calculateScore(results, child, overrideTestType = null) {
            let typeToUse = overrideTestType || this.activeTestType;
            if (!typeToUse) return { totalScore: 0, grammarScore: 0, status: 'UNKNOWN', childAge: 0 };

            const testId = typeToUse.toLowerCase();
            const isFRAKIS = testId.includes('frakis');
            const isSBE3 = testId.includes('kt3') || testId.includes('sbe-3');
            
            const testData = SBE_DATA[testId] || SBE_DATA['kt3'];
            const questions = testData ? testData.grammarQuestions : [];

            const birthdate = child ? child.birthdate : null;
            const ageInMonths = isFRAKIS 
                ? this.calculateFrakisAge(birthdate) 
                : this.calculateAgeInMonths(birthdate);

            let vocabScore = 0;

            if (isFRAKIS) {
                const iceBreakers = ["mama", "papa", "oma", "ball", "nein"];
                const allSelected = [...(results.words || []), ...(results.manualWords || [])];
                let validCount = 0;
                allSelected.forEach(w => {
                    const wordStr = (typeof w === 'string' ? w : w.word).toLowerCase();
                    if (!iceBreakers.includes(wordStr)) validCount++;
                });
                vocabScore = validCount;
            } else {
                vocabScore = (results.words ? results.words.length : 0) + (results.manualWords ? results.manualWords.length : 0);
            }

            let grammarScore = 0;
            let usesCombinations = false;
            let totalScore = vocabScore; 
            let status = 'OK';
            let statusLabel = 'Unauffällig';
            let normTable = null;
            let grammarStats = null;

            if (isFRAKIS) {
                // For FRAKIS, check the specific combo question
                const comboAns = results.grammar ? results.grammar['frakis_combos'] : null;
                if (comboAns === 'oft' || comboAns === 'manchmal') {
                    usesCombinations = true;
                    grammarScore = 1;
                }

                const frakisData = SBE_DATA['frakis_k'];
                let lookupAge = ageInMonths;
                if (lookupAge < 18) lookupAge = 18;
                if (lookupAge > 30) lookupAge = 30;

                if (frakisData.norms && frakisData.norms[lookupAge]) {
                    const table = frakisData.norms[lookupAge];
                    normTable = table; 
                    if (vocabScore >= table.excellent) { status = 'EXCELLENT'; statusLabel = 'Oberhalb des Normbereichs'; }
                    else if (vocabScore >= table.upper) { status = 'UPPER_NORM'; statusLabel = 'Oberer Normbereich'; }
                    else if (vocabScore >= table.middle) { status = 'MIDDLE_NORM'; statusLabel = 'Mittlerer Normbereich'; }
                    else if (vocabScore >= table.lower) { status = 'LOWER_NORM'; statusLabel = 'Unterer Normbereich'; }
                    else { status = 'RISK'; statusLabel = 'Unterhalb des Normbereichs'; }
                }
                if (frakisData.grammar_stats && frakisData.grammar_stats[lookupAge]) {
                    grammarStats = frakisData.grammar_stats[lookupAge];
                }
            } else if (isSBE3) {
                if (questions && questions.length > 0) {
                    questions.forEach((q, index) => {
                        const answer = results.grammar ? results.grammar[q.id] : undefined;
                        // SBE-3 Question 1 is always the Combo Question
                        if (index === 0) { if (answer === true) { grammarScore += 1; usesCombinations = true; } } 
                        else {
                            if (q.type === 'boolean' && answer === true) grammarScore++;
                            else if (q.type === 'selection' && answer === q.correctOption) grammarScore++;
                        }
                    });
                }
                totalScore = vocabScore + (grammarScore * 6);
                const norms = { minGrammar: (ageInMonths <= 34 ? 10 : (ageInMonths <= 37 ? 11 : 12)), minTotal: (ageInMonths <= 34 ? 119 : (ageInMonths <= 37 ? 123 : 142)) };
                if (grammarScore < norms.minGrammar || totalScore < norms.minTotal) { status = 'RISK'; statusLabel = 'Auffällig'; }
            } else {
                // SBE-2 Logic
                if (results.grammar && (results.grammar['word_combos'] === true || results.grammar['g1_combos'] === true)) {
                    grammarScore = 1;
                    usesCombinations = true;
                }
                totalScore = vocabScore + grammarScore;
                const minTotal = (ageInMonths <= 22) ? 13 : 19;
                if (totalScore < minTotal) { status = 'RISK'; statusLabel = 'Auffällig'; }
            }

            return {
                testType: isFRAKIS ? 'FRAKIS' : (isSBE3 ? 'SBE-3' : 'SBE-2'),
                vocabScore, grammarScore, totalScore, status, statusLabel,
                normTable, grammarStats, usesCombinations, 
                childAge: ageInMonths
            };
        },

        calculateFrakisAge(birthdate) {
            if (!birthdate) return 0;
            const birth = new Date(birthdate);
            const now = new Date();
            let months = (now.getFullYear() - birth.getFullYear()) * 12;
            months -= birth.getMonth();
            months += now.getMonth();
            const dayOfTest = now.getDate();
            const dayOfBirth = birth.getDate();
            if (dayOfTest < dayOfBirth) months--;
            
            let daysOver = 0;
            if (dayOfTest >= dayOfBirth) daysOver = dayOfTest - dayOfBirth;
            else {
                const lastMonthDate = new Date(now.getFullYear(), now.getMonth(), 0);
                daysOver = (lastMonthDate.getDate() - dayOfBirth) + dayOfTest;
            }
            if (daysOver >= 16) months++;
            return months <= 0 ? 0 : months;
        },

        calculateAgeInMonths(birthdate) {
            if (!birthdate) return 0; 
            const birth = new Date(birthdate);
            const now = new Date();
            let months = (now.getFullYear() - birth.getFullYear()) * 12;
            months -= birth.getMonth();
            months += now.getMonth();
            if (now.getDate() < birth.getDate()) months--;
            return months <= 0 ? 0 : months;
        },

        async submitManualEntry(childId, words = [], combos = []) {
            const {api} = useApiClient();
            const payload = {
                assessment_type: 'MANUAL',
                child_id: childId,
                spoken_words: words,
                manual_words: [], 
                word_combinations: combos,
                uses_combinations: combos.length > 0
            };
            try {
                await api.post('progress/submit/', payload);
                return true;
            } catch (e) {
                console.error(e);
                throw e;
            }
        },
        
        clearAssessment() {
            this.spokenWords = [];
            this.wordCombinations = [];
            this.grammarAnswers = {};
            this.isCombinationUnlocked = false;
        },

        async fetchHistory(childId) {
            const {api} = useApiClient();
            try {
                const response = await api.get('progress/history/');
                if (childId) {
                    return response.data.filter(h => h.child === childId); 
                }
                return response.data;
            } catch (error) {
                console.error(error);
                return [];
            }
        },

        async fetchAssessmentDetail(id) {
            const {api} = useApiClient();
            try {
                const response = await api.get(`progress/history/${id}/`);
                return response.data;
            } catch (error) {
                console.error(error);
                return null;
            }
        },
        
        async fetchVocabulary(childId) {
            const {api} = useApiClient();
            try {
                const response = await api.get(`progress/vocabulary/${childId}/`);
                return response.data; 
            } catch (error) {
                console.error(error);
                return { words: [], combinations: [] };
            }
        },

        async deleteWord(childId, word) {
            const {api} = useApiClient();
            try {
                await api.delete(`progress/vocabulary/${childId}/delete/${word}/`);
                return true;
            } catch (e) {
                console.error(e);
                return false;
            }
        },

        async fetchGrowthData(childId) {
            const {api} = useApiClient();
            try {
                const response = await api.get(`progress/vocabulary/${childId}/growth/`);
                return response.data; 
            } catch (error) {
                console.error(error);
                return [];
            }
        },
    },
});