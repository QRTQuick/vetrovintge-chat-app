import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../core/services/chat_service.dart';
import '../../data/models/message_model.dart';
import '../../presentation/providers/auth_provider.dart';
import '../../presentation/providers/chat_provider.dart';
import '../../presentation/providers/user_provider.dart';
import '../../presentation/widgets/chat_bubble.dart';
import '../../presentation/widgets/message_input.dart';

class ChatScreen extends ConsumerStatefulWidget {
  final String chatId;
  final String receiverId;
  final String receiverName;

  const ChatScreen({
    Key? key,
    required this.chatId,
    required this.receiverId,
    required this.receiverName,
  }) : super(key: key);

  @override
  ConsumerState<ChatScreen> createState() => _ChatScreenState();
}

class _ChatScreenState extends ConsumerState<ChatScreen>
    with WidgetsBindingObserver {
  late TextEditingController _messageController;
  late ScrollController _scrollController;

  @override
  void initState() {
    super.initState();
    _messageController = TextEditingController();
    _scrollController = ScrollController();
    
    // Add app lifecycle observer for presence
    WidgetsBinding.instance.addObserver(this);
  }

  @override
  void dispose() {
    _messageController.dispose();
    _scrollController.dispose();
    WidgetsBinding.instance.removeObserver(this);
    super.dispose();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    final user = ref.read(authStateProvider).valueOrNull;
    if (user == null) return;

    if (state == AppLifecycleState.resumed) {
      ref.read(presenceServiceProvider).updatePresence(
            userId: user.uid,
            isOnline: true,
          );
    } else if (state == AppLifecycleState.paused) {
      ref.read(presenceServiceProvider).updatePresence(
            userId: user.uid,
            isOnline: false,
          );
    }
  }

  void _sendMessage() async {
    if (_messageController.text.trim().isEmpty) return;

    final user = ref.read(authStateProvider).valueOrNull;
    if (user == null) return;

    final contentent = _messageController.text;
    _messageController.clear();

    final success = await ref.read(messageProvider.notifier).sendMessage(
          chatId: widget.chatId,
          senderId: user.uid,
          receiverId: widget.receiverId,
          content: contentent,
          type: MessageType.text,
        );

    if (!success && mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Failed to send message')),
      );
    }

    _scrollToBottom();
  }

  void _scrollToBottom() {
    Future.delayed(const Duration(milliseconds: 100), () {
      if (_scrollController.hasClients) {
        _scrollController.animateTo(
          _scrollController.position.maxScrollExtent,
          duration: const Duration(milliseconds: 300),
          curve: Curves.easeOut,
        );
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final user = ref.watch(authStateProvider).valueOrNull;
    final messagesAsync = ref.watch(messagesProvider(widget.chatId));
    final typingAsync = ref.watch(typingIndicatorProvider(widget.chatId));
    final receiverAsync =
        ref.watch(userProfileProvider(widget.receiverId));
    final messageState = ref.watch(messageProvider);

    if (user == null) {
      return const Scaffold(
        body: Center(child: Text('User not authenticated')),
      );
    }

    return Scaffold(
      appBar: AppBar(
        title: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Text(widget.receiverName),
            receiverAsync.when(
              data: (receiver) {
                if (receiver == null) return const SizedBox.shrink();
                return Text(
                  receiver.isOnline ? 'Online' : 'Offline',
                  style: Theme.of(context).textTheme.bodySmall,
                );
              },
              loading: () => const SizedBox.shrink(),
              error: (error, st) => const SizedBox.shrink(),
            ),
          ],
        ),
        actions: [
          IconButton(
            icon: const Icon(Icons.call),
            onPressed: () {},
          ),
          IconButton(
            icon: const Icon(Icons.info),
            onPressed: () {},
          ),
        ],
      ),
      body: Column(
        children: [
          // Messages List
          Expanded(
            child: messagesAsync.when(
              data: (messages) {
                if (messages.isEmpty) {
                  return const Center(
                    child: Text('No messages yet. Start a conversation!'),
                  );
                }

                // Reverse to show newest at bottom
                final reversedMessages = messages.reversed.toList();

                return ListView.builder(
                  controller: _scrollController,
                  reverse: true,
                  itemCount: reversedMessages.length,
                  itemBuilder: (context, index) {
                    final message = reversedMessages[index];
                    final isCurrentUser = message.senderId == user.uid;

                    return ChatBubble(
                      message: message,
                      isCurrentUser: isCurrentUser,
                      onDelete: (deletedMessage) async {
                        await ref
                            .read(messageProvider.notifier)
                            .deleteMessage(
                              widget.chatId,
                              deletedMessage.messageId,
                            );
                      },
                    );
                  },
                );
              },
              loading: () => const Center(
                child: CircularProgressIndicator(),
              ),
              error: (error, st) => Center(
                child: Text('Error: $error'),
              ),
            ),
          ),

          // Typing Indicator
          typingAsync.when(
            data: (typingUsers) {
              if (typingUsers.isEmpty) return const SizedBox.shrink();

              return Padding(
                padding: const EdgeInsets.all(8.0),
                child: Text(
                  '${typingUsers.join(", ")} is typing...',
                  style: Theme.of(context).textTheme.bodySmall,
                ),
              );
            },
            loading: () => const SizedBox.shrink(),
            error: (error, st) => const SizedBox.shrink(),
          ),

          // Message Input
          MessageInput(
            controller: _messageController,
            onSend: _sendMessage,
            isLoading: messageState.isLoading,
          ),
        ],
      ),
    );
  }
}
