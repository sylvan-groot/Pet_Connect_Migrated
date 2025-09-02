<template>
  <Panel
    v-if="chatService.currentChat && chatService.currentChat.value"
    :collapsed="minimized"
    style="z-index: 9999"
    class="fixed ease-in bottom-0 md:right-0  "
    :class="isBig?'h-full w-full md:w-[800px] md:h-[720px]':'w-full md:w-[400px] md:h-fit'"
  >
    <template #header>
      <div class="w-full bg-primary flex rounded-t py-2 items-center max-w-100">
<!--        chat resize btn, if life is good and its sunny you can try this again-->
<!--        <i v-if="!isMobile" class="pi self-center mr-2 -rotate-90 ml-2" :class="isBig?'pi-window-minimize':'pi-window-maximize'" @click="changeScreenSize()"></i>-->

        <p class="text-xl grow ml-2">Chat: {{ chatService.currentChat.value.receiver }}</p>
        <Badge v-if="hasNewMsg" class="mr-2" value="New message" severity="danger"></Badge>
        <i
          class="pi self-center mr-4"
          @click="changeMinimizeState()"
          :class="minimized ? 'pi-sort-up-fill' : 'pi-sort-down-fill'"
        ></i>
        <i class="pi pi-times self-center mr-2" @click="chatService.closeChat()"></i>
      </div>
    </template>
    <template #default>
      <div
        id="chat-content"
        ref="chatContent"
        class="flex flex-col gap-2 mt-2 bg-gray-400/5 p-2 rounded-xl overflow-y-auto max-h-[300px] min-h-[50px]"
        :class="isBig?'max-h-[600px]':'max-h-[300px]'"
      >
        <div
          v-for="msg in chatService.currentChat.value.messages"
          :key="msg"
          class="flex"
          id="msg"
          :class="msg.user === userId ? 'justify-end' : 'justify-start'"
        >
          <Tag :class="msg.user === userId ? 'bg-primary' : 'bg-green-600'" class="max-w-[100%]">
            <div class="w-full flex flex-col">
              <p class="text-white text-base font-normal max-w-100 text-wrap break-words">{{ msg.message }}</p>
              <div class="flex items-center max-w-100">
                <i v-if="msg.created" class="pi pi-clock text-white text-center"> </i>
                <a class="text-white font-normal font-sm ml-2">{{
                  getFormattedDate(msg.created)
                }}</a>
              </div>
            </div>
          </Tag>
        </div>
      </div>
    </template>
    <template #footer>
      <Message class="my-2" v-if="chatService.errorMessages.value" severity="error">
        {{ chatService.errorMessages.value }}
      </Message>
      <div class="w-full flex flex-row items-center mt-2">
        <InputText
          @keydown.enter="sendMsg()"
          :invalid="msg.length > 200"
          v-model="msg"
          type="text"
          class="w-full rounded-xl p-2 mr-2 grow"
          placeholder="Type a message..."
        />
        <Button :disabled="!msg || msg.length > 200" @click="sendMsg()" icon="pi pi-send" rounded aria-label="Send" />
      </div>
        <Message v-if="msg.length > 200" severity="error" class="mr-2">
          Message is too long</Message>
    </template>
  </Panel>
</template>
<script setup>
import { onMounted, onUnmounted, ref, watch } from 'vue'
import userService from '@/services/userService.js'
import chatService from '@/services/chatService.js'

const minimized = ref(false)
const msg = ref('')
const chatContent = ref(null)
const isBig = ref(false)

const userId = ref(userService.getUserId())
const hasNewMsg = ref(false)
const isMobile = ref( window.matchMedia('(max-width: 1024px)').matches);
function scrollToBottom() {
  if (!chatContent.value) {
    return
  }
  chatContent.value.scrollTo({
    top: chatContent.value.scrollHeight,
    behavior: 'smooth',
  })
}

function getFormattedDate(date) {
  date = new Date(date)
  const parsedDate = typeof date === 'string' ? new Date(date) : new Date(Number(date))
  return parsedDate.toLocaleString('en-GB', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

async function sendMsg() {
  if(!msg.value) return
  const success = await chatService.sendMessage(msg.value)
  if (success) {
    scrollToBottom()
    msg.value = ''
  }
}

function handleMessageAdded() {
  if (minimized.value) hasNewMsg.value = true

  setTimeout(() => {
    scrollToBottom()
  }, 750)
}

function changeMinimizeState() {
  minimized.value = !minimized.value
  if (!minimized.value) {
    hasNewMsg.value = false
    setTimeout(() => {
      scrollToBottom()
    }, 750)
  }
  else{
    isBig.value = false
  }
}

function changeScreenSize(){
  isBig.value = !isBig.value
}

watch(
  () => userService.token.value,
  (token) => {
    if (token) {
      userId.value = userService.getUserId()
    }
    else {
      chatService.closeChat()
    }
  },
)

watch(
  () => chatService.templateMessage.value,
  (newTemplateMessage) => {
    if (newTemplateMessage) {
      msg.value = newTemplateMessage
    }
  },
)
onMounted(() => {
  window.addEventListener('message-added', handleMessageAdded)
})

onUnmounted(() => {
  window.removeEventListener('message-added', handleMessageAdded)
})
</script>
<style scoped>
:deep() {
  .p-panel-content {
    padding-bottom: 0;
  }

  .p-panel-header {
    padding: 0 !important;
  }
}
</style>
