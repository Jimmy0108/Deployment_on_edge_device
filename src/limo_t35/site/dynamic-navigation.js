import {buildPlan, places} from './navigation.js';

// 任務更新表單依目前步驟取得剩餘站點，去掉重複的站點 ID。
export function remainingTasks(route, index) {
    return [...new Set(route.slice(index).flatMap(step => step.stopId ? [step.stopId] : []))];
}

// 背景規劃與交接先驗證候選順序，拒絕缺站、重複和已取消站點。
export function validateTaskOrder(expected, proposed) {
    if (new Set(expected).size !== expected.length || !expected.every(id => places.has(id)) ||
        !Array.isArray(proposed) || proposed.length !== expected.length ||
        new Set(proposed).size !== expected.length || !proposed.every(id => expected.includes(id))) {
        throw new Error('規劃回覆有遺漏、重複或已取消的地點');
    }
    return [...proposed];
}

// considerReplan 傳入候選與位置，取回續行、切換、停等或完成的決策。
export function boundaryDecision(update, pose, nextStep) {
    const outstanding = update.ids.filter(id => !update.completed.has(id));
    if (!outstanding.length) return {action: 'finish'};
    if (update.phase === 'planning') {
        return {action: nextStep && outstanding.includes(nextStep.taskId) ? 'keep' : 'hold'};
    }

    const proposed = update.candidate?.filter(id => !update.completed.has(id));
    for (const order of proposed ? [proposed, outstanding] : [outstanding]) {
        try {
            validateTaskOrder(outstanding, order);
            const destinationId = order.at(-1);
            const steps = buildPlan(pose, destinationId, {stopIds: order});
            return {action: 'switch', steps, destinationId, fallback: order === outstanding};
        } catch {
            // Try the requested order with the current simulation pose before holding.
        }
    }
    return {action: 'hold'};
}
