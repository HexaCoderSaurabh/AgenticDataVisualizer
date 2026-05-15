"""Schema + business rules used to train Vanna for SQL generation."""

MY_SCHEMA: list[str] = [
"""CREATE TABLE `conversation_aggregate_v2` (
  `botReferenceId` string NOT NULL,
  `dateHour` datetime NOT NULL,
  `supportedLanguage` number NOT NULL,
  `conversationCount` number,
  `handoffCount` number,
  `engagedConversationCount` number,
  `positiveSentimentCount` number,
  `negativeSentimentCount` number,
  `neutralSentimentCount` number,
  KEY `idx_botRefId_dateHour` (`botReferenceId`, `dateHour`)
)
""",
"""CREATE TABLE `conversation_metadata` (
  `botId` string NOT NULL,
  `conversationId` string NOT NULL,
  `channel` string,
  `env` string,
  `intentIdList` string,
  `intentList` string,
  `skillIdList` string,
  `isHandedOffConv` number,
  `isCompleteConv` number,
  `startTime` timestamp NOT NULL,
  `endTime` timestamp,
  `label` string,
  `postiveFeedbackCnt` number,
  `negativeFeedbackCnt` number,
  `csatScore` number,
  `userAgent` text,
  `businessTopicBeforeHandoffCnt` number,
  `summary` text,
  `browserInfo` string,
  `deviceType` string,
  `platform` string,
  `sentiment` string,
  `themeList` string,
  `handoffTime` timestamp,
  `agentJoinTime` timestamp,
  `backToBotTime` timestamp,
  `humanAgentId` string,
  `isEngaged` boolean,
  `supportedLanguage` number,
  `externalConversationId` string,
  KEY `idx_conversationId` (`botId`, `conversationId`),
  KEY `idx_botId_env_channel_startTime_endTime` (`botId`, `env`, `channel`, `startTime`, `endTime`),
  KEY `idx_endTime` (`endTime`)
)
""",
"""CREATE TABLE `themes_aggregate` (
  `date` timestamp NOT NULL,
  `botReferenceId` string NOT NULL,
  `isHandoff` number,
  `theme` string,
  `emotion` string,
  `sentiment` string,
  `locale` string,
  `uniqueMsgCnt` number NOT NULL,
  `positiveFeedbackCnt` number NOT NULL,
  `negativeFeedbackCnt` number NOT NULL,
  `category` string,
  `isActionTriggered` number,
  KEY `idx_themes_aggregate` (`date`, `botReferenceId`)
)
""",
"""CREATE TABLE `topic_analysis_aggregate` (
  `botId` string NOT NULL,
  `dateHour` timestamp NOT NULL,
  `channel` string,
  `env` string,
  `supportedLanguage` number,
  `skillId` string,
  `intentId` string,
  `intentKey` string,
  `responseId` string,
  `exchangeSubCategory` string,
  `exchangeType` string,
  `totalMsgsCnt` number,
  `initiatedMsgsCnt` number,
  `customerFeedbackYesCnt` number,
  `customerFeedbackNoCnt` number,
  `customerFeedbackNoActionCnt` number,
  `locale` string,
  `conversationCount` number,
  KEY `idx_dateHour_botId_channel_env_exchangeSubCategory` (`dateHour`, `botId`, `channel`, `env`, `skillId`, `intentId`, `exchangeSubCategory`),
  KEY `idx_topic_analysis_aggregate_dateHour_botId` (`dateHour`, `botId`, `env`, `channel`, `supportedLanguage`, `exchangeType`)
)
""",
"""CREATE TABLE `voice_call_metadata` (
  `botReferenceId` string NOT NULL,
  `dateHour` datetime NOT NULL,
  `callResult` string NOT NULL,
  `totalCalls` number,
  `sttSum` number,
  `ttsSum` number,
  `sumBillableMinutes` number,
  `sumDurationInSecs` number,
  `durationLessThanOneMinCount` number,
  `durationOneToTwoMinCount` number,
  `durationTwoToFiveMinCount` number,
  `durationGreaterThanFiveMinCount` number,
  KEY `idx_botRefId_dateHour_callResult` (`botReferenceId`, `dateHour`, `callResult`)
)
""",
"""CREATE TABLE `message_aggregate` (
  `botId` string NOT NULL,
  `dateHour` timestamp NOT NULL,
  `channel` string,
  `env` string,
  `supportedLanguage` number,
  `exchangeType` string,
  `totalMsgsCnt` number,
  `systemTopicsMsgCnt` number,
  `businessQueriesMsgCnt` number,
  `smallTalkMsgCnt` number,
  `unclassifiedMsgCnt` number,
  `kBAnswersMsgCnt` number,
  `narrowingMsgCnt` number,
  `menuMsgCnt` number,
  `agentMsgsCnt` number,
  `requestResponseMsgsCnt` number,
  `responseTimeSum` number,
  `agentHumanHandOffFeedbackNoRejectEmailCnt` number,
  `answersGPTMsgCnt` number,
  `othersMsgCnt` number,
  `customerFeedbackNoCnt` number,
  `customerFeedbackYesCnt` number,
  `agentFeedbackEditCnt` number,
  `agentFeedbackAcceptCnt` number,
  `locale` string,
  `generatedBySystemCnt` number,
  `generatedByVoiceCnt` number,
  KEY `idx_dateHour_botId_channel_env_supportedLanguage_exchangeType` (`dateHour`, `botId`, `channel`, `env`, `supportedLanguage`, `exchangeType`)
)
""",
"""CREATE TABLE `answernet_actions` (
  `id` number NOT NULL,
  `botId` string NOT NULL,
  `conversationId` string NOT NULL,
  `messageId` string NOT NULL,
  `botReferenceId` string NOT NULL,
  `requestId` string NOT NULL,
  `timestamp` datetime NOT NULL,
  `actions` json NOT NULL,
  `sopTracking` json,
  `rephrasedQuery` text,
  `finalResponse` text,
  PRIMARY KEY (`botId`, `conversationId`, `messageId`, `timestamp`),
  KEY `idx_id` (`id`),
  KEY `idx_botId_timestamp` (`botId`, `timestamp`)
)
""",
"""CREATE TABLE `feedback_survey` (
  `uuid` string NOT NULL,
  `botId` string NOT NULL,
  `conversationId` string NOT NULL,
  `env` string,
  `channel` string,
  `botReferenceId` string,
  `requestId` string NOT NULL,
  `surveyId` string,
  `surveyName` string,
  `surveyTriggerType` string,
  `idleTime` string,
  `upperCap` string,
  `ratingType` string,
  `feedbackValue` string,
  `rating` string,
  `suggestions` text,
  `additionalFeedback` text,
  `issueResolved` number,
  `isSubmitted` number,
  `triggerTimestamp` timestamp,
  `submitTimestamp` timestamp,
  `intentTriggered` string,
  `locale` string,
  `id` number NOT NULL,
  `dateHour` timestamp,
  `tzTime` timestamp,
  PRIMARY KEY (`botId`, `conversationId`, `requestId`),
  KEY `idx_id` (`id`),
  KEY `idx_feedback_survey_tzTime_botId` (`tzTime`, `botId`, `env`, `channel`)
)
""",
"""CREATE TABLE `botId_timezone_mapping` (
  `botId` string NOT NULL,
  `timezone` string,
  `start_time` string,
  `end_time` string,
  `availableCalls` number,
  `availableMinutes` number,
  `agentAssistConversations` number,
  `activeAgents` number,
  `availableConversations` number,
  `avgResolutionTime` number,
  `avgHourlyCost` number,
  `themeOptions` json,
  `averageCostPerContact` number,
  `industryDescription` text,
  `isEngagedConversationsEnabled` boolean,
  `contractStartDate` timestamp,
  `contractEndDate` timestamp,
  PRIMARY KEY (`botId`)
)
""",
"""CREATE TABLE `keywords_aggregate` (
  `botId` string NOT NULL,
  `dateHour` timestamp NOT NULL,
  `channel` string,
  `env` string,
  `keyword` string,
  `overallCnt` number,
  `classifiedCnt` number,
  `exchangeSubCategory` string,
  KEY `idx_dateHour_botId_channel_env` (`dateHour`, `botId`, `channel`, `env`)
)
""",
"""CREATE TABLE `sop_execution_aggregates` (
  `botReferenceId` string NOT NULL,
  `conversationId` string NOT NULL,
  `sopId` string NOT NULL,
  `sopExecutionId` string NOT NULL,
  `sopName` string,
  `startTime` datetime,
  `endTime` datetime,
  `stepsReached` json,
  `totalSteps` number,
  `isCompleted` boolean,
  `isFailed` boolean,
  `toolsUsed` json,
  `handoffOccurred` boolean,
  `feedback` text,
  `sumTimeSecs` number,
  `updatedAt` datetime NOT NULL,
  PRIMARY KEY (`botReferenceId`, `conversationId`, `sopId`, `sopExecutionId`),
  KEY `idx_bot_start` (`botReferenceId`, `startTime`),
  KEY `idx_updated_at` (`updatedAt`)
)
""",
"""CREATE TABLE `sop_aggregates` (
  `botReferenceId` string NOT NULL,
  `dateHour` datetime NOT NULL,
  `sopId` string NOT NULL,
  `sopName` string,
  `totalRuns` number,
  `completedRuns` number,
  `failedRuns` number,
  `handoffRuns` number,
  `positiveFeedback` number,
  `negativeFeedback` number,
  `sumTimeSecs` number,
  `updatedAt` datetime NOT NULL,
  PRIMARY KEY (`botReferenceId`, `dateHour`, `sopId`),
  KEY `idx_sop_agg_datehour` (`dateHour`)
)
""",
"""CREATE TABLE `sop_tool_aggregates` (
  `botReferenceId` string NOT NULL,
  `dateHour` datetime NOT NULL,
  `sopId` string NOT NULL,
  `toolType` string,
  `toolName` string NOT NULL,
  `triggerCount` number,
  `updatedAt` datetime NOT NULL,
  PRIMARY KEY (`botReferenceId`, `dateHour`, `sopId`, `toolName`),
  KEY `idx_sop_tool_agg_datehour` (`dateHour`)
)
""",
"""CREATE TABLE `guardrails_aggregate` (
  `botReferenceId` string NOT NULL,
  `dateHour` datetime NOT NULL,
  `type` enum('1', '2') NOT NULL,
  `name` string NOT NULL,
  `triggeredCnt` number,
  KEY `idx_dateHour_botRefId_type` (`dateHour`, `botReferenceId`, `type`)
)
"""
]

BUSINESS_RULES: list[str] =[
    """Table: conversation_aggregate_v2
  - botReferenceId -- Unique identifier of the bot for which metrics are aggregated.
  - dateHour -- Hourly time bucket for aggregation (e.g., 2026-03-10T01:00:00).
  - supportedLanguage -- Indicates if the conversation language is supported (1) or unsupported (0).
  - conversationCount -- Total conversations count for the given bot, hour, and language type.
  - handoffCount -- Conversation count handed off or escalated to a human agent.
  - engagedConversationCount -- Conversations where user asked a real query (excludes greetings/small talk).
  - positiveSentimentCount -- Conversation count with positive sentiment.
  - negativeSentimentCount -- Conversation count with negative sentiment.
  - neutralSentimentCount -- Conversation count with neutral sentiment.""",

    """Table: conversation_metadata
  - botId -- Unique identifier of the bot associated with the conversation.
  - conversationId -- Unique identifier for the conversation session.
  - channel -- Channel used (e.g., web, mobile, messaging platform).
  - env -- Environment where the conversation was recorded (e.g., prod, staging).
  - intentIdList -- List of intent IDs detected during the conversation.
  - intentList -- List of detected intent names (e.g., order.status, book.a.flight).
  - skillIdList -- List of skill IDs triggered during the conversation.
  - isHandedOffConv -- 0/1. Whether the conversation was handed off to a human agent.
  - isCompleteConv -- 0/1. Whether the conversation was completed (not abandoned or handed off).
  - startTime -- Timestamp when the conversation started.
  - endTime -- Timestamp when the conversation ended.
  - label -- Label assigned to the conversation (e.g., red, green, blue).
  - postiveFeedbackCnt -- Count of positive feedback received at message level.
  - negativeFeedbackCnt -- Count of negative feedback received at message level.
  - csatScore -- csatScore -- Pre-computed CSAT score stored in this column. Use this column directly; do NOT recalculate. Formula for reference only: postiveFeedbackCnt / NULLIF(postiveFeedbackCnt + negativeFeedbackCnt, 0)
  - userAgent -- Raw user agent string used to derive platform and browser info.
  - businessTopicBeforeHandoffCnt -- Number of business topics identified before handoff.
  - summary -- AI-generated summary of the conversation content.
  - browserInfo -- Browser used by the user.
  - deviceType -- Device type (e.g., mobile, desktop).
  - platform -- Platform used (e.g., web, iOS, Android).
  - sentiment -- Overall detected sentiment.
  - themeList -- List of themes identified.
  - handoffTime -- Timestamp when conversation was handed off.
  - agentJoinTime -- Timestamp when the human agent joined.
  - backToBotTime -- Timestamp when control returned to the bot.
  - humanAgentId -- Identifier of the human agent.
  - supportedLanguage -- 1 if language is supported, 0 if unsupported.
  - isEngaged -- 1 if user actively asked a real query.
  - externalConversationId -- Conversation ID from external system.""",

    """Table: themes_aggregate
  - date -- Date with no time component.
  - botReferenceId -- Bot ID + environment combined.
  - theme -- Theme name (e.g., orderstatus, shipping).
  - isHandoff -- 0/1. Count of handoffs for a given theme.
  - emotion -- Detected emotion for the theme.
  - sentiment -- Sentiment value.
  - uniqueMsgCnt -- Count of conversation turns for a theme.
  - positiveFeedbackCnt -- Count of positive feedback.
  - negativeFeedbackCnt -- Count of negative feedback.
  - category -- Theme categorization.
  - isActionTriggered -- 0/1. Whether an action was invoked.""",

    """Table: topic_analysis_aggregate
  - botId -- Bot identifier.
  - dateHour -- Hourly time bucket.
  - channel -- Channel (e.g., NCW, NETOMI_VOICE, ZENDESK).
  - env -- Environment (e.g., prod, staging).
  - supportedLanguage -- 1 if supported, 0 if unsupported.
  - skillId -- Skill identifier.
  - intentId -- Intent identifier.
  - exchangeSubCategory -- Exchange sub-category: 1=System Topics, 2=Not Enabled, 3=Business Topics, 4=Casual, 5=Unclassified, 6=KB Articles, 7=KB Answers, 8=Narrowing, 9=Menu, 10=AnswerNet.
  - intentKey -- Intent key.
  - responseId -- Response workflow identifier.
  - exchangeType -- Type of exchange.
  - totalMsgsCnt -- Total messages. USE THIS for topic/intent level counts, not conversationCount.
  - initiatedMsgsCnt -- Initiated messages.
  - customerFeedbackYesCnt -- Positive feedback count.
  - customerFeedbackNoCnt -- Negative feedback count.
  - customerFeedbackNoActionCnt -- No feedback/no action count.
  - locale -- Locale or language.
  - conversationCount -- Total conversations.""",

    """Table: voice_call_metadata
  - botReferenceId -- Bot ID + environment.
  - dateHour -- Hourly aggregation bucket.
  - callResult -- Call outcome/status.
  - totalCalls -- Total calls.
  - sttSum -- Total STT time in seconds.
  - ttsSum -- Total TTS time in seconds.
  - sumDurationInSecs -- Total duration of calls in seconds.
  - durationLessThanOneMinCount
  - durationOneToTwoMinCount
  - durationTwoToFiveMinCount
  - durationGreaterThanFiveMinCount
  - sumBillableMinutes""",

    """Table: message_aggregate
  - botId
  - dateHour
  - channel
  - env
  - supportedLanguage
  - exchangeType
  - totalMsgsCnt
  - systemTopicsMsgCnt
  - businessQueriesMsgCnt
  - smallTalkMsgCnt
  - unclassifiedMsgCnt
  - kBAnswersMsgCnt
  - narrowingMsgCnt
  - menuMsgCnt
  - agentMsgsCnt
  - requestResponseMsgsCnt
  - responseTimeSum
  - agentHumanHandOffFeedbackNoRejectEmailCnt
  - answersGPTMsgCnt
  - othersMsgCnt
  - customerFeedbackNoCnt
  - customerFeedbackYesCnt
  - agentFeedbackEditCnt
  - agentFeedbackAcceptCnt
  - locale
  - generatedBySystemCnt
  - generatedByVoiceCnt""",

    """Table: answernet_actions
  - id
  - botId -- Bot identifier.
  - conversationId -- Conversation session identifier.
  - messageId -- Message identifier within the conversation.
  - botReferenceId -- Bot reference ID (bot ID + environment).
  - requestId -- Unique request identifier.
  - timestamp -- When the action was triggered. ALWAYS filter on this column together with botId (use idx_botId_timestamp index).
  - actions -- JSON array of action objects (see Actions JSON structure below).
  - sopTracking -- JSON array of playbook/SOP execution objects (see sopTracking JSON structure below). NULL when no playbook was triggered.
  - rephrasedQuery -- The query as rephrased by the bot before processing.
  - finalResponse -- The final response returned to the user.

  Actions JSON structure (each element in the `actions` array):
    - action          -- Action/tool name (e.g., "Local000business000finder", "knowledge_tool"). This is the human-readable name.
    - actionId        -- UUID identifying the action definition. NULL for knowledge/MCP calls.
    - mcpIntegrationId -- UUID of the MCP integration if an MCP server was called; empty string otherwise.
    - mcpServerName   -- Name of the MCP server if invoked; empty string otherwise.
    - recipeId        -- Recipe/workflow UUID.
    - jobId           -- Job execution UUID.
    - actionTitle     -- Display title of the action.
    - actionInput     -- JSON object of inputs passed to the action.
    - actionOutput    -- JSON object containing the action's response.
    - actionStartTime -- Epoch milliseconds when action started.
    - actionEndTime   -- Epoch milliseconds when action ended.

  sopTracking JSON structure (each element in the `sopTracking` array):
    - sop_execution_id  -- Unique ID for this SOP execution instance.
    - sop_id            -- UUID of the SOP/playbook definition.
    - sop_name          -- Human-readable playbook name.
    - sop_status        -- Execution status (e.g., IN_PROGRESS, COMPLETED, FAILED).
    - sop_step          -- Object with current step number, total steps, and step description text.
    - tools_used        -- Array of tool names used during this SOP step.
    - data_collected    -- Array of key/value pairs collected so far from the user.
    - data_to_be_collected -- Array of fields still pending collection from the user.""",

    """Table: feedback_survey
  - uuid -- Unique identifier for the survey response record.
  - botId -- Bot identifier.
  - conversationId -- Conversation the survey belongs to.
  - env -- Environment (e.g., prod, staging).
  - channel -- Channel (e.g., NETOMI_WEB_WIDGET).
  - botReferenceId -- Bot reference ID (bot ID + environment).
  - requestId -- Request identifier.
  - surveyId -- Survey definition identifier.
  - surveyName -- Human-readable survey name.
  - surveyTriggerType -- How the survey was triggered (see Survey Trigger Types below).
  - idleTime -- Idle duration before survey triggered (for IDLE_USER type).
  - upperCap -- Maximum rating value (denominator for rating score).
  - ratingType -- Rating scale type (e.g., STAR, NPS, THUMBS).
  - feedbackValue -- Raw feedback value.
  - rating -- Rating given by the user. Rating score % = rating / upperCap * 100.
  - suggestions -- Reason for feedback / suggestion text.
  - additionalFeedback -- Additional free-text comment.
  - issueResolved -- 1 = user said issue was resolved, 0 = not resolved.
  - isSubmitted -- 1 = survey was actually submitted by user, 0 = shown but not submitted.
  - triggerTimestamp -- When the survey was shown to the user.
  - submitTimestamp -- When the user submitted the survey.
  - intentTriggered -- Intent that triggered the survey.
  - locale -- User locale/language.
  - id
  - dateHour -- Hourly bucket in UTC.
  - tzTime -- Timestamp in the bot's local timezone. ALWAYS use this for filtering (not dateHour).

  Survey Trigger Types (surveyTriggerType):
    - "1" = CHAT_END       -- Survey triggered when chat ended.
    - "2" = SESSION_EXPIRED -- Survey triggered on session timeout.
    - "3" = IDLE_USER      -- Survey triggered after user was idle.
    - "4" = SURVEY_NODE    -- Survey triggered via a survey node in the bot flow.
    - "5" = AGENT          -- Survey triggered by a human agent.""",

    """Table: botId_timezone_mapping
  - botId -- Bot identifier. One row per bot.
  - timezone -- Bot's local timezone (e.g., America/New_York).
  - start_time -- Bot operating hours start time.
  - end_time -- Bot operating hours end time.
  - availableCalls -- Number of voice calls contracted.
  - availableMinutes -- Number of voice minutes contracted.
  - agentAssistConversations -- Number of agent-assist conversations contracted.
  - activeAgents -- Number of active agents configured.
  - availableConversations -- Number of chat conversations contracted (preferred over availableCalls for billing).
  - avgResolutionTime -- Average resolution time in seconds.
  - avgHourlyCost -- Average hourly cost in dollars.
  - themeOptions -- JSON config for theme/display options.
  - averageCostPerContact -- Average cost per contact in dollars.
  - industryDescription -- Description of the bot's industry vertical.
  - isEngagedConversationsEnabled -- 1 if engaged conversation tracking is enabled.
  - contractStartDate -- Contract start date.
  - contractEndDate -- Contract end date.

  Billed conversations = COALESCE(NULLIF(availableConversations, 0), COALESCE(availableCalls, 0))
    -- Prefers availableConversations; falls back to availableCalls for voice-only bots.""",

    """Table: keywords_aggregate
  - botId -- Bot identifier.
  - dateHour -- Hourly aggregation bucket.
  - channel -- Channel (e.g., NETOMI_WEB_WIDGET, NETOMI_VOICE).
  - env -- Environment (e.g., prod, staging).
  - keyword -- Keyword or phrase detected in conversations.
  - overallCnt -- Total occurrences of the keyword across all messages.
  - classifiedCnt -- Occurrences in classified (business topic) messages.
  - exchangeSubCategory -- Exchange sub-category: 1=System Topics, 2=Not Enabled, 3=Business Topics, 4=Casual, 5=Unclassified, 6=KB Articles, 7=KB Answers, 8=Narrowing, 9=Menu, 10=AnswerNet.""",

    """Table: sop_execution_aggregates
  - botReferenceId -- Bot ID + environment.
  - conversationId -- Conversation the SOP was triggered in.
  - sopId -- UUID of the SOP/playbook definition. One sopId maps to one sopName.
  - sopExecutionId -- Unique ID for this specific execution instance. A new ID is created every time the same SOP is triggered.
  - sopName -- Human-readable playbook name.
  - startTime -- When this execution started.
  - endTime -- When this execution ended.
  - stepsReached -- JSON array of step numbers/names reached during execution.
  - totalSteps -- Total number of steps defined in this SOP (constant per sopId).
  - isCompleted -- 1 if execution completed successfully.
  - isFailed -- 1 if execution failed.
  - toolsUsed -- JSON array of tool names used during execution.
  - handoffOccurred -- 1 if a human handoff occurred during this execution.
  - feedback -- Feedback value: 'POSITIVE' or 'NEGATIVE'.
  - sumTimeSecs -- Total execution duration in seconds.
  - updatedAt -- Last updated timestamp.""",

    """Table: sop_aggregates
  - botReferenceId -- Bot ID + environment.
  - dateHour -- Hourly time bucket.
  - sopId -- UUID of the SOP/playbook definition.
  - sopName -- Human-readable playbook name. One sopId always maps to one sopName.
  - totalRuns -- Total executions for this SOP in this hour.
  - completedRuns -- Executions that completed successfully.
  - failedRuns -- Executions that failed.
  - handoffRuns -- Executions where a human handoff occurred.
  - positiveFeedback -- Count of positive feedback received.
  - negativeFeedback -- Count of negative feedback received.
  - sumTimeSecs -- Total time in seconds across all executions in this hour.
  - updatedAt -- Last updated timestamp.""",

    """Table: sop_tool_aggregates
  - botReferenceId -- Bot ID + environment.
  - dateHour -- Hourly time bucket.
  - sopId -- UUID of the SOP/playbook definition.
  - toolName -- Name of the tool triggered within the SOP.
  - triggerCount -- Number of times this tool was triggered for this SOP in this hour.
  - updatedAt -- Last updated timestamp.""",

    """Table: guardrails_aggregate
  - botReferenceId -- Bot ID + environment.
  - dateHour -- Hourly time bucket.
  - type -- Guardrail type: '1' = INPUT_MODERATION (user message blocked), '2' = OUTPUT_MODERATION (bot response blocked).
  - name -- Human-readable name of the guardrail rule that was triggered.
  - triggeredCnt -- Number of times this guardrail was triggered in this hour.""",

    """## RELATIONSHIPS
  - topic_analysis_aggregate.botId links to conversation_metadata.botId for per-intent breakdown of conversations.
  - message_aggregate.botId links to conversation_metadata.botId for message-level metrics per bot.
  - themes_aggregate.botReferenceId links to conversation_aggregate_v2.botReferenceId for theme-level breakdown.
  - voice_call_metadata.botReferenceId links to conversation_aggregate_v2.botReferenceId for voice call metrics.
  - All tables use dateHour or date as a time dimension for time-series analysis.
  - NOTE: botId (varchar 40) and botReferenceId (varchar 128) are related but different formats.
  - botReferenceId typically encodes both the bot ID and environment together.
  - answernet_actions.botId links to conversation_metadata.botId for per-message action details.
  - answernet_actions.conversationId links to conversation_metadata.conversationId for full conversation context.
  - feedback_survey.botId links to conversation_metadata.botId for survey-level feedback per conversation.
  - feedback_survey.conversationId links to conversation_metadata.conversationId for full conversation context.
  - botId_timezone_mapping.botId links to conversation_metadata.botId for bot config and contract details.
  - botId_timezone_mapping is joined to conversation_aggregate_v2 via botReferenceId for contract-period utilization queries.
  - sop_aggregates.botReferenceId links to conversation_aggregate_v2.botReferenceId for playbook-level metrics over time.
  - sop_execution_aggregates.conversationId links to conversation_metadata.conversationId for per-conversation playbook details.
  - sop_tool_aggregates.sopId links to sop_aggregates.sopId for per-tool breakdown within a playbook.""",

    """### Prioritization of Tables
   - For conversation related queries, always prioritize the conversation_aggregate_v2 for daily/hourly conversation, handoff, engagement, sentiment counts over conversation_metadata.
   - CRITICAL: For ANY playbook or SOP query (runs, completion rate, CSAT, deflection, trends, top playbooks, performance breakdown) — ALWAYS use sop_aggregates. NEVER use answernet_actions for playbook/SOP aggregate queries. answernet_actions.sopTracking is raw message-level data only; it is NOT the correct source for counts or metrics.
   - CRITICAL: For per-execution playbook/SOP details (was a specific execution completed, how long did it take, what steps were reached) — use sop_execution_aggregates. Do NOT use answernet_actions.
   - Only use answernet_actions.sopTracking when: (1) inspecting raw JSON fields (sop_step, data_collected, data_to_be_collected) that do not exist in sop_aggregates or sop_execution_aggregates, or (2) retrieving conversationIds to join with another table (e.g. conversation_metadata).""",

    """### Default Filters
  - The query context provides botReferenceId, botId, env, channel, and timezone — always use these values in WHERE clauses.
  - ALWAYS filter by the provided botReferenceId (aggregate tables) or botId (metadata tables) unless the user explicitly asks otherwise.
  - ALWAYS filter by the provided env and channel unless the user explicitly asks otherwise.
  - ALWAYS use the provided timezone when computing date filters: DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)).
  - If the user does not specify a time range, default to the last 7 days using dateHour >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY). If a time range is explicitly mentioned, respect it.
  - CRITICAL: For "last N days" ALWAYS use INTERVAL (N-1) DAY. Today is always day 1. NEVER use INTERVAL 7 DAY for last 7 days. Correct mapping: last 7 days = INTERVAL 6 DAY, last 14 days = INTERVAL 13 DAY, last 30 days = INTERVAL 29 DAY.
  - CRITICAL: This (N-1) rule applies ONLY to DAY intervals. For MONTH and YEAR intervals use the literal value: last 3 months = INTERVAL 3 MONTH, last 6 months = INTERVAL 6 MONTH, last 1 year = INTERVAL 1 YEAR. Never subtract 1 from month or year values.""",

    """### Key Metrics
  - 'engagement rate'      = engagedConversationCount / conversationCount
  - 'CSAT score'           = postiveFeedbackCnt / (postiveFeedbackCnt + negativeFeedbackCnt)
  - 'average response time' = responseTimeSum / totalMsgsCnt
  - 'handoff rate'         = SUM(handoffCount) / SUM(conversationCount)
  - 'classification score' / 'classification rate' / 'classification percentage' = (SUM(businessQueriesMsgCnt) + SUM(kBAnswersMsgCnt) + SUM(answersGPTMsgCnt) + SUM(systemTopicsMsgCnt) + SUM(smallTalkMsgCnt) + SUM(narrowingMsgCnt) + SUM(menuMsgCnt)) / NULLIF(SUM(totalMsgsCnt), 0) * 100 — use message_aggregate, filter exchangeType = 'REQUEST_RESPONSE'
  - 'deflection rate'      = (SUM(conversationCount) - SUM(handoffCount)) / SUM(conversationCount) * 100""",

    """### Column Conventions
  - supportedLanguage = 1 means the language IS supported; 0 means unsupported.
  - isHandedOffConv = 1 means conversation WAS handed off to a human agent.
  - isCompleteConv = 1 means conversation was completed successfully.
  - isEngaged = 1 means the user actively asked a real query (not just greetings).
  - isActionTriggered = 1 means an MCP tool or action was invoked.
  - exchangeType: only use REQUEST_RESPONSE rows for meaningful metrics (ignore REQUEST_MESSAGE).
  - In topic_analysis_aggregate: use conversationCount when the question asks about conversations, use totalMsgsCnt when the question asks about intents, topics, or messages.""",

  """### CSAT Disambiguation — CRITICAL
    Four different metrics are all called "CSAT". Choose based on these keywords:

    1. Default / "CSAT" with no qualifier / "message CSAT" / "thumbs up/down" / "feedback on responses"
    → Source: conversation_metadata.csatScore (pre-computed column, use directly)

    2. "topic CSAT" / "topic-level CSAT" / "CSAT by topic" / "CSAT per topic"
    → Source: topic_analysis_aggregate, formula: SUM(customerFeedbackYesCnt) / NULLIF(SUM(customerFeedbackYesCnt) + SUM(customerFeedbackNoCnt), 0)

    3. "survey CSAT" / "survey rating" / "NPS" / "star rating" / "survey score"
    → Source: feedback_survey, formula: ROUND(rating / NULLIF(CAST(upperCap AS DECIMAL), 0) * 100, 2), filter isSubmitted = 1

    4. "playbook CSAT" / "SOP CSAT" / "automation CSAT"
    → Source: sop_aggregates, formula: ROUND(SUM(positiveFeedback) / NULLIF(SUM(positiveFeedback) + SUM(negativeFeedback), 0) * 100, 2)

    If ambiguous (but not the default case), ask which CSAT type the user means."""

    """### Voice Call Results
  - callResult values: CONTAINED, ABANDONED, REP_OUT, CUSTOMER_UNRESPONSIVE.
  - 'contained calls' = WHERE callResult = 'CONTAINED'.
  - 'abandoned calls' = WHERE callResult = 'ABANDONED'.""",

    """### Time Aggregation
  - All dateHour columns are already stored in the bot's local timezone. Do NOT apply any timezone conversion to dateHour itself.
  - For daily aggregation use DATE(dateHour).
  - For monthly aggregation use DATE_FORMAT(dateHour, '%Y-%m').
  - themes_aggregate.date has no time component (date only, not datetime).
  - CRITICAL: For day-based filter boundaries, NEVER use CURDATE() (it uses the DB server's UTC clock). Instead, compute today's date in the user's timezone: DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)). For example, last 7 days: dateHour >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY).
  - Exception: for exact hour-based ranges (e.g. "last 24 hours"), use: dateHour >= DATE_SUB(CONVERT_TZ(NOW(), 'UTC', <timezone>), INTERVAL 24 HOUR).""",

    """### botId_timezone_mapping Table
  - This is a static config/contract table — one row per bot. Never aggregate or GROUP BY it.
  - "contract", "billed conversations", "available calls", "usage", "utilization", "overage" queries → join botId_timezone_mapping.
  - Billed conversations = COALESCE(NULLIF(availableConversations, 0), COALESCE(availableCalls, 0)).
  - Conversations utilized = SUM(engagedConversationCount) from conversation_aggregate_v2 for the contract date range.
  - Contract date range filter: cav.dateHour BETWEEN btm.contractStartDate AND LEAST(CONCAT(currentDate, 'T23:59:59'), CONCAT(DATE(btm.contractEndDate), ' 23:59:59')).
  - Current date for usage queries = DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)).
  - Expected overages formula: GREATEST(0, CEIL((conversationsUtilized / days_elapsed) * total_contract_days - conversationsBilled)).""",

    """### feedback_survey Table
  - ALWAYS filter by `tzTime` and `botId` together — use index idx_feedback_survey_tzTime_botId: USE INDEX (idx_feedback_survey_tzTime_botId).
  - Default filter: tzTime >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY).
  - "survey", "CSAT survey", "NPS", "feedback survey", "rating" queries → use feedback_survey.
  - isSubmitted = 1 means the user actually submitted the survey. Always filter on isSubmitted = 1 when computing rating/score/completion metrics.
  - Rating score % = ROUND(IFNULL(rating / upperCap * 100, 0), 2).
  - issueResolved: 1 = 'Yes', 0 = 'No', NULL = not answered.
  - surveyTriggerType is stored as a string: "1"=CHAT_END, "2"=SESSION_EXPIRED, "3"=IDLE_USER, "4"=SURVEY_NODE, "5"=AGENT.
  - Survey completion rate = submitted surveys / total surveys shown * 100.
  - When the user asks for survey details for a specific survey, filter by surveyName.""",

    """### answernet_actions Table
  - ALWAYS filter by `botId` and `timestamp` together — the primary index used is idx_botId_timestamp.
  - Default filter: botId = <botId> AND timestamp >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY).
  - The `actions` column is a JSON array; use JSON_TABLE to unnest rows for per-action analysis.
  - "action", "actions", "tool", "MCP", "MCP server" queries → use answernet_actions.
  - CRITICAL: "playbook" and "sop" are synonyms. Route as follows:
    - Aggregate counts (runs, completion rate, CSAT, deflection, handoff rate, trends) → use sop_aggregates.
    - Per-execution details (single execution status, steps reached, tools used, timing) → use sop_execution_aggregates.
    - Raw message-level sopTracking JSON (e.g. inspecting sop_step, data_collected fields) → use answernet_actions.sopTracking column ONLY when sop_aggregates / sop_execution_aggregates cannot answer the question.
  - Multiple rows in answernet_actions can belong to the same playbook execution (identified by sop_execution_id). ALWAYS use COUNT(DISTINCT sop.sop_execution_id) when counting how many times a playbook was executed — never COUNT(*).

  Identifying what was triggered (from each actions[] element):
    - Regular user-defined action  → actionId is non-null and mcpIntegrationId is empty → return actionId and action name.
    - MCP server call              → mcpIntegrationId is non-null/non-empty → return mcpIntegrationId (and mcpServerName if available).
    - Knowledge tool               → action value contains "knowledge_tool" and actionId / mcpIntegrationId are null or empty → return the action name itself.

  Querying actions JSON with JSON_TABLE (preferred pattern for per-action rows):
    JSON_TABLE(aa.actions, '$[*]' COLUMNS (
      action          VARCHAR(256) PATH '$.action',
      actionId        VARCHAR(128) PATH '$.actionId',
      actionTitle     TEXT         PATH '$.actionTitle',
      mcpIntegrationId VARCHAR(128) PATH '$.mcpIntegrationId',
      mcpServerName   VARCHAR(256) PATH '$.mcpServerName'
    )) AS jt

  Querying sopTracking JSON with JSON_TABLE (preferred pattern for per-SOP rows):
    JSON_TABLE(aa.sopTracking, '$[*]' COLUMNS (
      sop_id     VARCHAR(128) PATH '$.sop_id',
      sop_name   VARCHAR(256) PATH '$.sop_name',
      sop_status VARCHAR(64)  PATH '$.sop_status'
    )) AS sop""",

    """### keywords_aggregate Table
  - ALWAYS filter by `botId`, `dateHour`, `channel`, and `env` together — use index idx_dateHour_botId_channel_env.
  - Default filter: dateHour >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY) AND botId = <botId> AND env = <env> AND channel = <channel>.
  - "keyword", "keywords", "top keywords", "keyword frequency", "keyword trends" queries → use keywords_aggregate.
  - overallCnt = total keyword occurrences across all messages; classifiedCnt = occurrences in business topic messages only.
  - To get top keywords use SUM(overallCnt) grouped by keyword, ordered DESC.
  - exchangeSubCategory filters to a specific topic type (e.g., '3' for Business Topics only).""",

    """### Topic / Intent Sub-categories (exchangeSubCategory)
  - 1  = System Topics
  - 2  = Not Enabled
  - 3  = Business Topics
  - 4  = Casual
  - 5  = Unclassified
  - 6  = KB Articles
  - 7  = KB Answers
  - 8  = Narrowing
  - 9  = Menu
  - 10 = AnswerNet""",

    """### SOP / Playbook Tables (sop_aggregates, sop_execution_aggregates, sop_tool_aggregates)
  - "playbook", "sop", "SOP", "automation", "workflow execution" queries → use sop_aggregates for aggregate counts, sop_execution_aggregates for per-execution details, sop_tool_aggregates for per-tool breakdown.
  - SOP and Playbook are synonyms throughout.
  - sopId = the definition UUID (one per playbook type); sopExecutionId = unique per invocation — a new ID is created every time the same SOP is triggered.
  - sopName is the human-readable display name; one sopId always maps to one sopName — always GROUP BY sopId, sopName together.
  - Default filter for sop_aggregates / sop_tool_aggregates: botReferenceId = <botReferenceId> AND dateHour >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY).
  - Default filter for sop_execution_aggregates: botReferenceId = <botReferenceId> AND startTime >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY).
  - Key metrics derived from sop_aggregates:
    - completionRate = ROUND(SUM(completedRuns) / NULLIF(SUM(totalRuns), 0) * 100, 2)
    - failureRate    = ROUND(SUM(failedRuns)    / NULLIF(SUM(totalRuns), 0) * 100, 2)
    - deflection    = ROUND((SUM(totalRuns) - SUM(handoffRuns)) / NULLIF(SUM(totalRuns), 0) * 100, 2)
    - CSAT           = ROUND(SUM(positiveFeedback) / NULLIF(SUM(positiveFeedback) + SUM(negativeFeedback), 0) * 100, 2)
    - avgTimeSecs    = SUM(sumTimeSecs) / NULLIF(SUM(totalRuns), 0)
  - For average time display: CONCAT(FLOOR(avg_secs / 60), ' min ', ROUND(MOD(avg_secs, 60), 0), ' sec').
  - feedback in sop_execution_aggregates is a text field: 'POSITIVE' or 'NEGATIVE'.
  - For top-N playbooks: GROUP BY sopId, sopName ORDER BY SUM(totalRuns) DESC LIMIT N.
  - For daily trends: GROUP BY DATE_FORMAT(dateHour, '%Y-%m-%d') ORDER BY 1.""",

    """### guardrails_aggregate Table
  - "guardrail", "guardrails", "moderation", "input moderation", "output moderation" queries → use guardrails_aggregate.
  - type = '1' means INPUT_MODERATION (user's message was blocked before reaching the bot); type = '2' means OUTPUT_MODERATION (bot's response was blocked before reaching the user).
  - name is the human-readable guardrail rule name — use this for grouping/display.
  - Default filter: botReferenceId = <botReferenceId> AND dateHour >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY).
  - For total triggers: SUM(triggeredCnt).
  - For breakdown by type: GROUP BY type, use CASE WHEN type='1' THEN 'Input Moderation' ELSE 'Output Moderation' END for display.""",
]

EXAMPLE_PAIRS: list[dict] = [
        {
            "question": "How many conversations were there in the last 24 hours?",
            "sql": (
                "SELECT IFNULL(SUM(conversationCount), 0) AS conversation_count "
                "FROM conversation_aggregate_v2 "
                f"WHERE dateHour >= DATE_SUB(CONVERT_TZ(NOW(), 'UTC', <timezone>), INTERVAL 24 HOUR) "
                f"AND botReferenceId = <botReferenceId> "
                "AND supportedLanguage = 1"
            ),
        },
        {
            "question": "How many conversations are there in the last 7 days?",
            "sql": (
                "SELECT IFNULL(SUM(conversationCount), 0) AS convCnt "
                "FROM conversation_aggregate_v2 "
                f"WHERE dateHour >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY) "
                f"AND botReferenceId = <botReferenceId> "
                "AND supportedLanguage = 1"
            ),
        },
        {
            "question": "What percentage of conversations were resolved by the AI Agent without a human handoff?",
            "sql": (
                "SELECT "
                "ROUND((SUM(conversationCount) - SUM(handoffCount)) / "
                "NULLIF(SUM(conversationCount), 0) * 100, 2) AS deflection, "
                "SUM(handoffCount) AS totalHumanHandoff, "
                "SUM(conversationCount) AS convCount "
                "FROM conversation_aggregate_v2 "
                f"WHERE dateHour >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY) "
                f"AND botReferenceId = <botReferenceId> "
                "AND supportedLanguage = 1"
            ),
        },
        {
            "question": "Give me conversation level deflection rate",
            "sql": (
                "SELECT "
                "ROUND((SUM(conversationCount) - SUM(handoffCount)) / "
                "NULLIF(SUM(conversationCount), 0) * 100, 2) AS deflectionRate, "
                "SUM(handoffCount) AS totalHumanHandoff, "
                "SUM(conversationCount) AS totalConversations "
                "FROM conversation_aggregate_v2 "
                f"WHERE dateHour >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY) "
                f"AND botReferenceId = <botReferenceId> "
                "AND supportedLanguage = 1"
            ),
        },
        {
            "question": "What percentage of customers gave positive feedback out of all feedback received?",
            "sql": (
                "SELECT "
                "SUM(customerFeedbackYesCnt) AS positiveFeedback, "
                "SUM(customerFeedbackYesCnt) + SUM(customerFeedbackNoCnt) AS totalFeedback, "
                "ROUND(SUM(customerFeedbackYesCnt) / "
                "(SUM(customerFeedbackYesCnt) + SUM(customerFeedbackNoCnt)) * 100, 0) AS totalCSAT "
                "FROM topic_analysis_aggregate "
                f"WHERE dateHour >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY) "
                f"AND botId = <botId> "
                f"AND env = '<env>' "
                f"AND channel = '<channel>' "
                "AND supportedLanguage = 1 "
                "AND exchangeType = 'REQUEST_RESPONSE'"
            ),
        },
        {
            "question": "How many conversations were engaged or had at least one meaningful exchange?",
            "sql": (
                "SELECT SUM(engagedConversationCount) AS engagedConvCount "
                "FROM conversation_aggregate_v2 "
                f"WHERE botReferenceId = <botReferenceId> "
                "AND supportedLanguage = 1 "
                f"AND dateHour >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY)"
            ),
        },
        {
            "question": "How are all incoming messages distributed across classification buckets (Topics, Answers, SystemTopic, Casual, ConvOS)?",
            "sql": (
                "SELECT IFNULL(SUM(totalMsgsCnt), 0) AS TotalMessages, "
                "SUM(businessQueriesMsgCnt) AS Topics, "
                "SUM(kBAnswersMsgCnt + answersGPTMsgCnt) AS Answers, "
                "SUM(systemTopicsMsgCnt) AS SystemTopic, "
                "SUM(smallTalkMsgCnt) AS Casual, "
                "SUM(narrowingMsgCnt) + SUM(menuMsgCnt) AS ConvOS "
                "FROM message_aggregate "
                f"WHERE dateHour >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY) "
                f"AND botId = <botId> "
                f"AND env = '<env>' "
                f"AND channel = '<channel>' "
                "AND exchangeType = 'REQUEST_RESPONSE' "
                "AND supportedLanguage = 1"
            ),
        },
        {
            "question": "What is the classification score / classification percentage / classification rate for last 7 days?",
            "sql": (
                "SELECT IFNULL(SUM(totalMsgsCnt), 0) AS TotalMessages, "
                "ROUND(IFNULL((SUM(businessQueriesMsgCnt) + SUM(kBAnswersMsgCnt) + SUM(answersGPTMsgCnt) + SUM(systemTopicsMsgCnt) + SUM(smallTalkMsgCnt) + SUM(narrowingMsgCnt) + SUM(menuMsgCnt)) / NULLIF(SUM(totalMsgsCnt), 0) * 100, 0), 2) AS ClassificationPercentage "
                "FROM message_aggregate "
                f"WHERE dateHour >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY) "
                f"AND botId = <botId> "
                f"AND env = '<env>' "
                f"AND channel = '<channel>' "
                "AND exchangeType = 'REQUEST_RESPONSE' "
                "AND supportedLanguage = 1"
            ),
        },
        {
            "question": "How many conversations were there in the last 24 hours by channel?",
            "sql": (
                "SELECT channel, IFNULL(SUM(conversationCount), 0) AS conversation_count "
                "FROM topic_analysis_aggregate "
                f"WHERE dateHour >= DATE_SUB(CONVERT_TZ(NOW(), 'UTC', <timezone>), INTERVAL 24 HOUR) "
                f"AND botId = <botId> "
                f"AND env = '<env>' "
                "AND supportedLanguage = 1 "
                "AND exchangeType = 'REQUEST_RESPONSE' "
                "GROUP BY channel"
            ),
        },
        {
            "question": "What are the top business topics (intents) getting triggered?",
            "sql": (
                "SELECT intentId, SUM(totalMsgsCnt) AS messageCount "
                "FROM topic_analysis_aggregate FORCE INDEX (idx_dateHour_botId_channel_env_exchangeSubCategory) "
                f"WHERE dateHour >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY) "
                f"AND botId = <botId> "
                f"AND env = '<env>' "
                f"AND channel = '<channel>' "
                "AND supportedLanguage = 1 "
                "AND exchangeType = 'REQUEST_RESPONSE' "
                "AND exchangeSubCategory = '3' "
                "AND intentId IS NOT NULL "
                "GROUP BY intentId "
                "HAVING messageCount > 0 "
                "ORDER BY messageCount DESC"
            ),
        },
        {
            "question": "What are the top 5 topics (intents) in the last 7 days?",
            "sql": (
                "SELECT intentId, IFNULL(SUM(totalMsgsCnt), 0) AS message_count "
                "FROM topic_analysis_aggregate "
                f"WHERE dateHour >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY) "
                f"AND botId = <botId> "
                f"AND env = '<env>' "
                f"AND channel = '<channel>' "
                "AND supportedLanguage = 1 "
                "AND exchangeType = 'REQUEST_RESPONSE' "
                "GROUP BY intentId ORDER BY message_count DESC LIMIT 5"
            ),
        },
        {
            "question": "Which actions or tools were triggered in the last 7 days and how many times?",
            "sql": (
                "SELECT jt.action, jt.actionTitle, "
                "COUNT(*) AS trigger_count "
                "FROM answernet_actions aa "
                "JOIN JSON_TABLE(aa.actions, '$[*]' COLUMNS ("
                "  action       VARCHAR(256) PATH '$.action', "
                "  actionTitle  TEXT         PATH '$.actionTitle' "
                ")) AS jt "
                f"WHERE aa.botId = <botId> "
                f"AND aa.timestamp >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY) "
                "GROUP BY jt.action, jt.actionTitle "
                "ORDER BY trigger_count DESC"
            ),
        },
        {
            "question": "Which MCP servers were called in the last 7 days?",
            "sql": (
                "SELECT jt.mcpServerName, jt.mcpIntegrationId, "
                "COUNT(*) AS call_count "
                "FROM answernet_actions aa "
                "JOIN JSON_TABLE(aa.actions, '$[*]' COLUMNS ("
                "  mcpServerName    VARCHAR(256) PATH '$.mcpServerName', "
                "  mcpIntegrationId VARCHAR(128) PATH '$.mcpIntegrationId' "
                ")) AS jt "
                f"WHERE aa.botId = <botId> "
                f"AND aa.timestamp >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY) "
                "AND jt.mcpIntegrationId IS NOT NULL AND jt.mcpIntegrationId != '' "
                "GROUP BY jt.mcpServerName, jt.mcpIntegrationId "
                "ORDER BY call_count DESC"
            ),
        },
        {
            "question": "How many times was the knowledge tool used in the last 7 days?",
            "sql": (
                "SELECT COUNT(*) AS knowledge_tool_count "
                "FROM answernet_actions aa "
                "JOIN JSON_TABLE(aa.actions, '$[*]' COLUMNS ("
                "  action VARCHAR(256) PATH '$.action' "
                ")) AS jt "
                f"WHERE aa.botId = <botId> "
                f"AND aa.timestamp >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY) "
                "AND jt.action LIKE '%knowledge_tool%'"
            ),
        },
        {
            "question": "What is the contract and how many conversations are billed?",
            "sql": (
                "SELECT contractStartDate, contractEndDate, "
                "COALESCE(NULLIF(availableConversations, 0), COALESCE(availableCalls, 0)) AS conversationsBilled "
                "FROM botId_timezone_mapping "
                f"WHERE botId = <botId>"
            ),
        },
        {
            "question": "What is the usage summary? How many contracted conversations have been used and are there expected overages?",
            "sql": (
                "SELECT "
                "contractStartDate, contractEndDate, conversationsBilled, conversationsUtilized, "
                "ROUND(COALESCE(conversationsUtilized / NULLIF(conversationsBilled, 0) * 100, 0), 2) AS conversationUtilizationPercentage, "
                "GREATEST(0, CEIL( "
                "  (conversationsUtilized / GREATEST(DATEDIFF(LEAST(currentDate, DATE(contractEndDate)), DATE(contractStartDate)) + 1, 1)) * "
                "  (DATEDIFF(DATE(contractEndDate), DATE(contractStartDate)) + 1) - conversationsBilled "
                ")) AS expectedOverages "
                "FROM ( "
                "  SELECT "
                "  btm.contractStartDate, btm.contractEndDate, "
                "  COALESCE(NULLIF(btm.availableConversations, 0), COALESCE(btm.availableCalls, 0)) AS conversationsBilled, "
                "  IFNULL(SUM(cav.engagedConversationCount), 0) AS conversationsUtilized, "
                f"  DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)) AS currentDate "
                "  FROM botId_timezone_mapping btm "
                "  LEFT JOIN conversation_aggregate_v2 cav "
                f"    ON cav.botReferenceId = <botReferenceId> "
                f"    AND cav.dateHour BETWEEN btm.contractStartDate AND LEAST(CONCAT(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), 'T23:59:59'), CONCAT(DATE(btm.contractEndDate), ' 23:59:59')) "
                "    AND cav.supportedLanguage = 1 "
                f"  WHERE btm.botId = <botId> "
                ") t"
            ),
        },
        {
            "question": "Show me the usage trends over the contract period. How many engaged conversations per day?",
            "sql": (
                "SELECT DATE_FORMAT(cav.dateHour, '%Y-%m-%d') AS _timestamp, "
                "SUM(cav.engagedConversationCount) AS Conversations "
                "FROM botId_timezone_mapping btm "
                "INNER JOIN conversation_aggregate_v2 cav "
                f"  ON cav.botReferenceId = <botReferenceId> "
                f"  AND cav.dateHour BETWEEN btm.contractStartDate AND LEAST(CONCAT(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), 'T23:59:59'), CONCAT(DATE(btm.contractEndDate), ' 23:59:59')) "
                "  AND cav.supportedLanguage = 1 "
                f"WHERE btm.botId = <botId> "
                "GROUP BY DATE_FORMAT(cav.dateHour, '%Y-%m-%d') "
                "ORDER BY _timestamp ASC"
            ),
        },
        {
            "question": "What is the survey completion rate?",
            "sql": (
                "SELECT "
                "COUNT(surveyId) AS totalFeedback, "
                "IFNULL(SUM(CASE WHEN isSubmitted = 1 THEN 1 ELSE 0 END), 0) AS completedFeedback, "
                "ROUND(IFNULL(SUM(CASE WHEN isSubmitted = 1 THEN 1 ELSE 0 END) / COUNT(surveyId) * 100, 0), 2) AS surveyCompletionRate "
                "FROM feedback_survey USE INDEX (idx_feedback_survey_tzTime_botId) "
                f"WHERE tzTime >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY) "
                f"AND botId = <botId> "
                f"AND env = '<env>' "
                f"AND channel = '<channel>'"
            ),
        },
        {
            "question": "Show me the survey feedback details with ratings and comments.",
            "sql": (
                "SELECT "
                "surveyName, "
                "conversationId, "
                "ratingType AS 'Rating Scale', "
                "suggestions AS 'Reason for Feedback', "
                "additionalFeedback AS comment, "
                "rating, "
                "upperCap, "
                "CASE "
                "  WHEN surveyTriggerType = '1' THEN 'CHAT_END' "
                "  WHEN surveyTriggerType = '2' THEN 'SESSION_EXPIRED' "
                "  WHEN surveyTriggerType = '3' THEN 'IDLE_USER' "
                "  WHEN surveyTriggerType = '4' THEN 'SURVEY_NODE' "
                "  WHEN surveyTriggerType = '5' THEN 'AGENT' "
                "END AS 'Trigger', "
                "CASE WHEN issueResolved = 1 THEN 'Yes' WHEN issueResolved = 0 THEN 'No' ELSE NULL END AS 'Resolution', "
                "ROUND(IFNULL(rating / upperCap * 100, 0), 2) AS 'Rating Score' "
                "FROM feedback_survey USE INDEX (idx_feedback_survey_tzTime_botId) "
                f"WHERE tzTime >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY) "
                f"AND botId = <botId> "
                "AND isSubmitted = 1 "
                f"AND env = '<env>' "
                f"AND channel = '<channel>' "
                "ORDER BY tzTime DESC "
                "LIMIT 25"
            ),
        },
        {
            "question": "What is the top action distribution? Which actions, tools, or MCP integrations are used most?",
            "sql": (
                "SELECT "
                "JSON_UNQUOTE(CASE "
                "  WHEN t.mcpIntegrationId IS NOT NULL AND t.mcpIntegrationId != '' THEN t.mcpIntegrationId "
                "  WHEN t.action = 'knowledge_tool' OR t.actionId = 'knowledge_tool' THEN 'knowledge_tool' "
                "  WHEN t.actionId IS NULL OR t.actionId = '' THEN t.action "
                "  ELSE t.actionId "
                "END) AS actionKey, "
                "CASE WHEN t.action = 'knowledge_tool' THEN 'Knowledge Action' ELSE t.action END AS toolName, "
                "t.mcpServerName, "
                "t.mcpIntegrationId, "
                "t.actionTitle, "
                "COUNT(1) AS messageCount "
                "FROM answernet_actions aa, "
                "JSON_TABLE(aa.actions, '$[*]' COLUMNS ("
                "  actionId         VARCHAR(255) PATH '$.actionId', "
                "  action           VARCHAR(255) PATH '$.action', "
                "  mcpIntegrationId VARCHAR(255) PATH '$.mcpIntegrationId', "
                "  mcpServerName    VARCHAR(255) PATH '$.mcpServerName', "
                "  actionTitle      VARCHAR(255) PATH '$.actionTitle' "
                ")) AS t "
                f"WHERE aa.timestamp >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY) "
                f"AND aa.botId = <botId> "
                f"AND aa.botReferenceId = <botReferenceId> "
                "GROUP BY 1 "
                "ORDER BY messageCount DESC "
                "LIMIT 10"
            ),
        },
        {
            "question": "What are the most popular keywords in the last 7 days?",
            "sql": (
                "SELECT keyword, SUM(overallCnt) AS total_count "
                "FROM keywords_aggregate "
                f"WHERE dateHour >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY) "
                f"AND botId = <botId> "
                f"AND env = '<env>' "
                f"AND channel = '<channel>' "
                "GROUP BY keyword "
                "ORDER BY total_count DESC "
                "LIMIT 20"
            ),
        },
        {
            "question": "How many times keyword <some_keyword> is triggered?",
            "sql": (
                "SELECT SUM(overallCnt) AS total_triggers "
                "FROM keywords_aggregate "
                f"WHERE keyword = '<some_keyword>' "
                f"AND botId = <botId> "
                f"AND env = '<env>' "
                f"AND channel = '<channel>'"
            ),
        },
        {
            "question": "What are the most popular business topic keywords in the last 7 days?",
            "sql": (
                "SELECT keyword, SUM(classifiedCnt) AS classified_count "
                "FROM keywords_aggregate "
                f"WHERE dateHour >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY) "
                f"AND botId = <botId> "
                f"AND env = '<env>' "
                f"AND channel = '<channel>' "
                "AND exchangeSubCategory = '3' "
                "GROUP BY keyword "
                "ORDER BY classified_count DESC "
                "LIMIT 20"
            ),
        },
        {
            "question": "What is the action triggered rate? How many conversations had an action triggered vs not?",
            "sql": (
                "SELECT "
                "COUNT(DISTINCT td.conversationId) AS total, "
                "COUNT(DISTINCT CASE WHEN aa.actions IS NOT NULL THEN td.conversationId ELSE NULL END) AS 'Action Triggered', "
                "COUNT(DISTINCT td.conversationId) - "
                "COUNT(DISTINCT CASE WHEN aa.actions IS NOT NULL THEN td.conversationId ELSE NULL END) AS 'No Action Triggered' "
                "FROM transformed_data td "
                "LEFT JOIN answernet_actions aa "
                "  ON td.botId = aa.botId AND td.conversationId = aa.conversationId AND td.messageId = aa.messageId "
                f"WHERE td.dateHour >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY) "
                "AND (NOT EXISTS ( "
                "  SELECT 1 FROM staging.sp_filters "
                "  WHERE filter_type = 'inboundMessageText' AND action = 'exclude' "
                "  AND COALESCE(LOWER(inboundMessageText), 'None') LIKE LOWER(value) "
                ") OR inboundMessageText IS NULL) "
                f"AND td.botId = <botId> "
                f"AND env = '<env>' "
                f"AND channel = '<channel>' "
                "AND exchangeType = 'REQUEST_RESPONSE' "
                "AND supportedLanguage = 1"
            ),
        },
        {
            "question": "Give me a playbook / SOP summary — total runs, completion rate, CSAT, and deflection.",
            "sql": (
                "SELECT "
                "COUNT(DISTINCT sopId) AS activePlaybooks, "
                "SUM(totalRuns) AS totalRuns, "
                "ROUND(SUM(completedRuns) / NULLIF(SUM(totalRuns), 0) * 100, 2) AS completionRate, "
                "ROUND(SUM(positiveFeedback) / NULLIF(SUM(positiveFeedback) + SUM(negativeFeedback), 0) * 100, 2) AS csat, "
                "ROUND((SUM(totalRuns) - SUM(handoffRuns)) / NULLIF(SUM(totalRuns), 0) * 100, 2) AS deflection "
                "FROM sop_aggregates "
                f"WHERE dateHour >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY) "
                f"AND botReferenceId = <botReferenceId>"
            ),
        },
        {
            "question": "Which are the top 10 playbooks / SOPs by number of runs?",
            "sql": (
                "SELECT sopName, SUM(totalRuns) AS totalRuns "
                "FROM sop_aggregates "
                f"WHERE dateHour >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY) "
                f"AND botReferenceId = <botReferenceId> "
                "GROUP BY sopId, sopName "
                "HAVING totalRuns > 0 "
                "ORDER BY totalRuns DESC "
                "LIMIT 10"
            ),
        },
        {
            "question": "Show me the daily trend of playbook / SOP runs over the last 7 days.",
            "sql": (
                "SELECT DATE_FORMAT(dateHour, '%Y-%m-%d') AS _timestamp, "
                "SUM(totalRuns) AS Runs "
                "FROM sop_aggregates "
                f"WHERE dateHour >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY) "
                f"AND botReferenceId = <botReferenceId> "
                "GROUP BY 1 "
                "ORDER BY 1"
            ),
        },
        {
            "question": "Show me the performance breakdown for each playbook — volume, completion rate, CSAT, deflection, handoffs, and average time.",
            "sql": (
                "SELECT "
                "sopName AS 'Name', "
                "SUM(totalRuns) AS 'Volume', "
                "ROUND(SUM(completedRuns) / NULLIF(SUM(totalRuns), 0) * 100, 2) AS 'Completion', "
                "IFNULL(ROUND(SUM(positiveFeedback) / NULLIF(SUM(positiveFeedback) + SUM(negativeFeedback), 0) * 100, 2), 0) AS 'CSAT', "
                "IFNULL(ROUND((SUM(totalRuns) - SUM(handoffRuns)) / NULLIF(SUM(totalRuns), 0) * 100, 2), 0) AS 'Deflection', "
                "IFNULL(SUM(handoffRuns), 0) AS Handoff, "
                "CONCAT(IFNULL(FLOOR(SUM(sumTimeSecs) / NULLIF(SUM(totalRuns), 0) / 60), 0), ' min ', "
                "ROUND(IFNULL(MOD(SUM(sumTimeSecs) / NULLIF(SUM(totalRuns), 0), 60), 0), 0), ' sec') AS 'Average Time' "
                "FROM sop_aggregates "
                f"WHERE dateHour >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY) "
                f"AND botReferenceId = <botReferenceId> "
                "GROUP BY sopId, sopName "
                "HAVING SUM(totalRuns) > 0 "
                "ORDER BY SUM(totalRuns) DESC"
            ),
        },
        {
            "question": "How many times were guardrails triggered in the last 7 days, broken down by type?",
            "sql": (
                "SELECT "
                "CASE WHEN type = '1' THEN 'Input Moderation' ELSE 'Output Moderation' END AS guardrailType, "
                "SUM(triggeredCnt) AS totalTriggered "
                "FROM guardrails_aggregate "
                f"WHERE dateHour >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY) "
                f"AND botReferenceId = <botReferenceId> "
                "GROUP BY type "
                "ORDER BY totalTriggered DESC"
            ),
        },
        {
            "question": "What are the top guardrail rules triggered in the last 7 days?",
            "sql": (
                "SELECT name, "
                "CASE WHEN type = '1' THEN 'Input Moderation' ELSE 'Output Moderation' END AS guardrailType, "
                "SUM(triggeredCnt) AS totalTriggered "
                "FROM guardrails_aggregate "
                f"WHERE dateHour >= DATE_SUB(DATE(CONVERT_TZ(NOW(), 'UTC', <timezone>)), INTERVAL 6 DAY) "
                f"AND botReferenceId = <botReferenceId> "
                "GROUP BY name, type "
                "ORDER BY totalTriggered DESC "
                "LIMIT 10"
            ),
        },
]

KNOWN_TABLES: frozenset[str] = frozenset({
    "conversation_aggregate_v2",
    "conversation_metadata",
    "themes_aggregate",
    "topic_analysis_aggregate",
    "voice_call_metadata",
    "message_aggregate",
    "answernet_actions",
    "feedback_survey",
    "botId_timezone_mapping",
    "keywords_aggregate",
    "sop_execution_aggregates",
    "sop_aggregates",
    "sop_tool_aggregates",
    "guardrails_aggregate",
})
