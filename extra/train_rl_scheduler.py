from stable_baselines3 import PPO
from .env import ProcessSchedulingEnv

def train_rl_scheduler(total_timesteps=150_000):
    env = ProcessSchedulingEnv(training=True)

    model = PPO(
        "MlpPolicy",
        env,
        learning_rate=1e-4,
        n_steps=1024,
        batch_size=32,
        gamma=0.99,
        verbose=1
    )

    model.learn(total_timesteps=total_timesteps)

    model.save("../models/rl_scheduler_model")
    print("RL Scheduler trained and saved.")


def evaluate_scheduler(model, episodes=10):
    env = ProcessSchedulingEnv()

    for episode in range(episodes):
        state = env.reset()
        total_reward = 0
        done = False

        while not done:
            action, _ = model.predict(state)
            state, reward, done, _ = env.step(action)
            total_reward += reward

        avg_waiting_time = np.mean([p.waiting_time for p in env.completed_processes])
        completion_time = env.current_time

        print(f"\nEpisode {episode + 1} Results:")
        print(f"Total Reward: {total_reward:.2f}")
        print(f"Average Waiting Time: {avg_waiting_time:.2f}")
        print(f"Total Completion Time: {completion_time}")
        print(f"Processes Completed: {len(env.completed_processes)}/{env.total_processes}")

        # Show completion time for each process
        print("\nPer-process Completion Times:")
        for p in sorted(env.completed_processes, key=lambda x: x.pid):
            print(f"Process {p.pid}: Completed at time {p.completion_time}, Waiting Time: {p.waiting_time}")



if __name__ == "__main__":
    train_rl_scheduler()
