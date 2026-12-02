<template>
  <div v-loading="loading" class="page">
    <div class="page-header">
      <div>
        <h2 class="page-title">
          {{ detail.title || '活动详情' }}
          <el-tag v-if="detail.status" :type="typeOf(ACTIVITY_STATUS, detail.status)" effect="light" class="ml-8">
            {{ detail.status_label || labelOf(ACTIVITY_STATUS, detail.status) }}
          </el-tag>
        </h2>
        <p class="page-desc">{{ detail.subtitle || detail.summary || '—' }}</p>
      </div>
      <div>
        <el-button @click="$router.push('/activities')">返回列表</el-button>
        <template v-if="!store.isStaff">
          <el-button v-if="canSignupNow" type="primary" :loading="acting" @click="onSignup">
            {{ signupFullButWaitlist ? '满员，加入候补' : '报名参加' }}
          </el-button>
          <el-button
            v-if="canCancelSignup"
            type="danger"
            plain
            :loading="acting"
            @click="onCancelSignup"
          >{{ mySignup?.status === 'waitlisted' ? '退出候补' : '取消报名' }}</el-button>
          <el-tag v-if="mySignup?.status === 'waitlisted'" type="warning" effect="light" class="ml-8">候补中，有名额释放将自动递补</el-tag>
          <el-button v-if="canCheckinNow" type="warning" :loading="acting" @click="onCheckin">签到</el-button>
          <el-button v-if="canCheckoutNow" type="success" :loading="acting" @click="onCheckout">签退</el-button>
          <el-button v-if="mySignup?.certificate_no" type="primary" plain @click="$router.push('/certificates')">我的证书</el-button>
        </template>
        <el-button
          v-if="canOperate && !['finished', 'pending_review'].includes(detail.status)"
          type="primary"
          @click="$router.push(`/activities/${detail.activity_id}/edit`)"
        >编辑活动</el-button>
        <el-button
          v-if="canOperate && ['draft', 'rejected', 'cancelled'].includes(detail.status)"
          type="warning"
          @click="onSubmitReview"
        >提交审批</el-button>
        <el-button
          v-if="canWriteSummary"
          type="success"
          @click="$router.push(`/activities/${detail.activity_id}/summary`)"
        >{{ hasSummary ? '查看/编辑总结' : '撰写总结' }}</el-button>
      </div>
    </div>

    <el-row :gutter="16">
      <el-col :md="store.isStaff ? 16 : 24">
        <div class="card-block">
          <el-descriptions :column="2" border>
            <el-descriptions-item label="分类">{{ labelOf(ACTIVITY_CATEGORY, detail.category) }}</el-descriptions-item>
            <el-descriptions-item label="活动来源">
              <el-tag :type="typeOf(ACTIVITY_SCOPE, detail.scope)" effect="plain">
                {{ labelOf(ACTIVITY_SCOPE, detail.scope) }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="地点">{{ detail.location || '—' }}</el-descriptions-item>
            <el-descriptions-item label="活动时间">{{ formatRange(detail.start_at, detail.end_at) }}</el-descriptions-item>
            <el-descriptions-item label="报名时间">{{ formatRange(detail.signup_start_at, detail.signup_end_at) }}</el-descriptions-item>
            <el-descriptions-item label="主办方">{{ detail.organizer_name || '—' }}</el-descriptions-item>
            <el-descriptions-item label="名额">
              {{ detail.capacity || '不限' }}
              <span v-if="detail.waitlist_count > 0" class="text-muted">（候补 {{ detail.waitlist_count }} 人）</span>
            </el-descriptions-item>
            <el-descriptions-item label="电子证书">
              {{ `签到${detail.checkout_enabled === false ? '' : '并签退'}后自动发放（唯一编号 · 图书馆落款）` }}
            </el-descriptions-item>
            <el-descriptions-item label="活动等级">
              <el-tag v-if="detail.level && detail.level !== 'none'" :type="typeOf(ACTIVITY_LEVEL, detail.level)" effect="plain">
                {{ labelOf(ACTIVITY_LEVEL, detail.level) }}
              </el-tag>
              <span v-else class="text-muted">未定级</span>
            </el-descriptions-item>
            <el-descriptions-item label="发布时间">{{ formatDateTime(detail.published_at) }}</el-descriptions-item>
            <el-descriptions-item v-if="detail.review_comment" label="审批意见" :span="2">
              {{ detail.review_comment }}（{{ detail.reviewed_by_name }}）
            </el-descriptions-item>
            <el-descriptions-item label="创建时间">{{ formatDateTime(detail.created_at, true) }}</el-descriptions-item>
            <el-descriptions-item label="更新时间">{{ formatDateTime(detail.updated_at, true) }}</el-descriptions-item>
          </el-descriptions>

          <h3 class="section-title mt-16">活动详情</h3>
          <div class="detail-content">{{ detail.content || '暂无详情内容' }}</div>
        </div>

        <div v-if="detail.ai_copy" class="card-block mt-16">
          <h3 class="section-title">AI 生成的宣传推文</h3>
          <div class="detail-content">{{ detail.ai_copy }}</div>
        </div>
      </el-col>

      <el-col v-if="store.isStaff" :md="8">
        <div class="card-block">
          <h3 class="section-title">报名与签到</h3>
          <el-progress type="dashboard" :percentage="signupPercent" :width="140" class="dashboard-block" />
          <div class="metric-row">
            <span>已报名</span><strong>{{ detail.signup_count ?? 0 }} 人</strong>
          </div>
          <div class="metric-row">
            <span>已签到</span><strong>{{ detail.checkin_count ?? 0 }} 人</strong>
          </div>
          <div class="metric-row">
            <span>候补中</span><strong>{{ detail.waitlist_count ?? 0 }} 人</strong>
          </div>
          <div class="metric-row">
            <span>名额上限</span><strong>{{ detail.capacity || '不限' }}</strong>
          </div>
          <div class="metric-row">
            <span>签退</span><strong>{{ detail.checkout_enabled === false ? '未启用（签到即完成）' : '已启用' }}</strong>
          </div>
          <el-divider />
          <div class="checkin-code-block">
            <h4 class="section-title">扫码签到</h4>
            <template v-if="checkinCode.code">
              <div class="checkin-qrcode" v-html="checkinCode.checkin_qrcode_svg"></div>
              <p class="checkin-code-text">
                签到码：<strong>{{ checkinCode.code }}</strong>（{{ checkinCode.checkin_count ?? 0 }} 人已签到）
              </p>
              <el-button size="small" :loading="acting" @click="onRefreshCode">刷新签到码</el-button>
            </template>
            <el-button v-else size="small" type="primary" plain :loading="acting" @click="onRefreshCode">生成签到码</el-button>
            <p class="form-tip">参与者扫描二维码 / 输入签到码完成签到；未生成签到码时参与者可直接点击签到</p>
          </div>
        </div>

        <div class="card-block mt-16">
          <h3 class="section-title">状态流转</h3>
          <el-timeline>
            <el-timeline-item v-for="s in statusFlow" :key="s.value" :type="s.type" :hollow="s.value !== detail.status">
              <span :class="{ 'text-muted': s.value !== detail.status }">{{ s.label }}</span>
            </el-timeline-item>
          </el-timeline>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  cancelSignup,
  checkinActivity,
  checkoutActivity,
  getActivity,
  getCheckinCode,
  refreshCheckinCode,
  signupActivity,
  submitActivity
} from '@/api/activity'
import { getActivitySummary } from '@/api/summary'
import { useUserStore } from '@/store/user'
import { ACTIVITY_CATEGORY, ACTIVITY_LEVEL, ACTIVITY_SCOPE, ACTIVITY_STATUS, PERM, labelOf, typeOf } from '@/constants'
import { formatDateTime, formatRange } from '@/utils/format'

const route = useRoute()
const store = useUserStore()
const loading = ref(false)
const detail = ref({})
const hasSummary = ref(false)
const acting = ref(false)
const checkinCode = ref({ code: '', checkin_qrcode_svg: '', checkin_count: 0 })

const mySignup = computed(() => detail.value.my_signup || null)

const canSignupNow = computed(() => {
  if (!store.can(PERM.ACTIVITY_SIGNUP)) return false
  if (mySignup.value && !['cancelled'].includes(mySignup.value.status)) return false
  if (detail.value.status !== 'published') return false
  const now = Date.now()
  const end = Date.parse(detail.value.signup_end_at || detail.value.start_at || '')
  return now < end && now < Date.parse(detail.value.start_at || '')
})

/** 名额已满但允许候补：报名按钮文案改为「加入候补」 */
const signupFullButWaitlist = computed(() => {
  const cap = detail.value.capacity || 0
  return cap > 0 && (detail.value.signup_count || 0) >= cap && detail.value.allow_waitlist !== false
})

const canCancelSignup = computed(() => {
  const signup = mySignup.value
  if (!signup || !['approved', 'waitlisted'].includes(signup.status)) return false
  if (signup.checked_in_at) return false
  return ['published'].includes(detail.value.status)
})

const canCheckinNow = computed(() => {
  const signup = mySignup.value
  if (!signup || signup.status !== 'approved' || signup.checked_in_at) return false
  return ['published', 'signup_closed', 'ongoing', 'finished'].includes(detail.value.status)
})

const canCheckoutNow = computed(() => {
  if (detail.value.checkout_enabled === false) return false
  const signup = mySignup.value
  return Boolean(signup?.checked_in_at && !signup?.checked_out_at)
})

const canOperate = computed(() => {
  if (store.can(PERM.ACTIVITY_MANAGE_ALL)) return true
  return detail.value.organizer_id === store.profile?.user_id && store.can(PERM.ACTIVITY_CREATE)
})

const canWriteSummary = computed(() => {
  if (!['ongoing', 'finished'].includes(detail.value.status)) return false
  return store.can(PERM.ACTIVITY_SUMMARY) || (detail.value.organizer_id === store.profile?.user_id && store.can(PERM.ACTIVITY_CREATE))
})

const signupPercent = computed(() => {
  if (!detail.value.capacity) return detail.value.signup_count ? 10 : 0
  return Math.min(100, Math.round(((detail.value.signup_count || 0) / detail.value.capacity) * 100))
})

// 状态主干（不含驳回/取消旁支；审批在「活动审批」页操作）
const FLOW_ORDER = ['draft', 'pending_review', 'published', 'signup_closed', 'ongoing', 'finished']
const statusFlow = computed(() =>
  ACTIVITY_STATUS.filter((s) => FLOW_ORDER.includes(s.value))
    .sort((a, b) => FLOW_ORDER.indexOf(a.value) - FLOW_ORDER.indexOf(b.value))
    .map((s) => ({ ...s, type: s.value === detail.value.status ? typeOf(ACTIVITY_STATUS, s.value) : 'info' }))
)

async function onSubmitReview() {
  try {
    const { value } = await ElMessageBox.prompt('提交管理员审批，审批通过后将定级发布。可填写提交说明：', '提交审批', {
      type: 'info',
      inputPlaceholder: '选填'
    })
    await submitActivity(detail.value.activity_id, value || '')
    ElMessage.success('已提交审批')
    detail.value = await getActivity(route.params.id)
  } catch (err) {
    if (err !== 'cancel') {
      /* 统一提示 */
    }
  }
}

async function reload() {
  detail.value = await getActivity(route.params.id)
  try {
    await getActivitySummary(route.params.id)
    hasSummary.value = true
  } catch {
    hasSummary.value = false
  }
}

async function onSignup() {
  acting.value = true
  try {
    await signupActivity(detail.value.activity_id)
    ElMessage.success(signupFullButWaitlist.value ? '已加入候补队列，有名额释放将自动递补' : '报名成功')
    await reload()
  } finally {
    acting.value = false
  }
}

async function onCancelSignup() {
  try {
    await ElMessageBox.confirm(
      mySignup.value?.status === 'waitlisted'
        ? '确定退出候补队列吗？'
        : '确定取消报名吗？释放的名额将自动递补给候补队列中的下一位。',
      '取消报名',
      { type: 'warning', confirmButtonText: '确定取消', cancelButtonText: '再想想' }
    )
  } catch {
    return
  }
  acting.value = true
  try {
    await cancelSignup(detail.value.activity_id)
    ElMessage.success('已取消报名')
    await reload()
  } finally {
    acting.value = false
  }
}

async function onCheckin() {
  let code = ''
  try {
    const { value } = await ElMessageBox.prompt(
      '若现场为扫码签到，请输入二维码中的签到码；未启用签到码可直接留空',
      '活动签到',
      { type: 'info', inputPlaceholder: '签到码（可留空）' }
    )
    code = (value || '').trim()
  } catch {
    return
  }
  acting.value = true
  try {
    await checkinActivity(detail.value.activity_id, code)
    ElMessage.success('签到成功')
    await reload()
  } finally {
    acting.value = false
  }
}

async function onRefreshCode() {
  acting.value = true
  try {
    checkinCode.value = await refreshCheckinCode(detail.value.activity_id)
    ElMessage.success('签到码已生成，请现场展示二维码')
  } finally {
    acting.value = false
  }
}

async function onCheckout() {
  acting.value = true
  try {
    const data = await checkoutActivity(detail.value.activity_id)
    if (data?.certificate) {
      ElMessage.success('签退成功，证书已发放，可在「我的证书」下载')
    } else {
      ElMessage.success('签退成功')
    }
    await reload()
  } finally {
    acting.value = false
  }
}

onMounted(async () => {
  loading.value = true
  try {
    await reload()
    // 主办方/管理员：加载已有签到码用于现场展示
    if (canOperate.value) {
      try {
        const data = await getCheckinCode(route.params.id)
        if (data?.checkin_code) {
          checkinCode.value = {
            code: data.checkin_code,
            checkin_qrcode_svg: data.checkin_qrcode_svg || '',
            checkin_count: data.checkin_count || 0
          }
        }
      } catch {
        /* 无签到码时展示生成按钮 */
      }
    }
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.section-title {
  font-size: 15px;
  margin: 0 0 12px;
}

.detail-content {
  white-space: pre-wrap;
  line-height: 1.8;
  color: #374151;
  background: #fafbfe;
  border-radius: 8px;
  padding: 12px 14px;
}

.dashboard-block {
  display: block;
  margin: 0 auto 12px;
  text-align: center;
}

.metric-row {
  display: flex;
  justify-content: space-between;
  padding: 6px 0;
  border-bottom: 1px dashed #eef1f6;
}

.ml-8 {
  margin-left: 8px;
}

.text-muted {
  color: #909399;
  font-size: 12px;
}

.form-tip {
  font-size: 12px;
  color: #909399;
  line-height: 1.5;
}

.checkin-code-block {
  text-align: center;
}

.checkin-qrcode {
  display: flex;
  justify-content: center;
  margin-bottom: 8px;
}

.checkin-qrcode :deep(svg) {
  width: 132px;
  height: 132px;
}

.checkin-code-text {
  margin: 0 0 10px;
  font-size: 13px;
}
</style>
