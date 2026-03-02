import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../presentation/providers/auth_provider.dart';

class HomeScreen extends ConsumerWidget {
  const HomeScreen({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final userProfileAsync = ref.watch(currentUserProfileProvider);

    return Scaffold(
      appBar: AppBar(
        title: const Text('Chats'),
        centerTitle: true,
        actions: [
          IconButton(
            icon: const Icon(Icons.search),
            onPressed: () {},
          ),
          PopupMenuButton(
            itemBuilder: (context) => [
              PopupMenuItem(
                child: const Text('Settings'),
                onTap: () {},
              ),
              PopupMenuItem(
                child: const Text('Logout'),
                onTap: () {
                  ref.read(authServiceProvider).signOut();
                },
              ),
            ],
          ),
        ],
      ),
      body: userProfileAsync.when(
        data: (userProfile) {
          return ListView(
            children: [
              ListTile(
                leading: CircleAvatar(
                  child: Text(
                    userProfile?.name.substring(0, 1).toUpperCase() ?? '?',
                  ),
                ),
                title: Text(userProfile?.name ?? 'Unknown'),
                subtitle: Text(userProfile?.phone ?? ''),
              ),
              const Divider(),
              // Chat list will be here
              Center(
                child: Text(
                  'No chats yet',
                  style: Theme.of(context).textTheme.bodyMedium,
                ),
              ),
            ],
          );
        },
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (error, stackTrace) => Center(child: Text('Error: $error')),
      ),
      floatingActionButton: FloatingActionButton(
        onPressed: () {},
        child: const Icon(Icons.message),
      ),
    );
  }
}
